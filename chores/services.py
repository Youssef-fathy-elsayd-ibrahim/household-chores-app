from datetime import timedelta

from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import (
    Badge,
    Chore,
    ChoreCompletion,
    Household,
    HouseholdInvitation,
    HouseholdMembership,
    Notification,
    UserBadge,
)


def household_for_user(user):
    return Household.objects.filter(memberships__user=user).first()


def invite_member(household, email, role=HouseholdMembership.Role.CHILD):
    invitation = HouseholdInvitation.objects.create(household=household, email=email, role=role)
    send_mail(
        f'Join {household.name}',
        f'Use invitation token {invitation.token} to join the household.',
        None,
        [email],
        fail_silently=True,
    )
    return invitation


def accept_invitation(invitation, user):
    if invitation.is_accepted or invitation.email.lower() != user.email.lower():
        return False
    HouseholdMembership.objects.get_or_create(
        household=invitation.household,
        user=user,
        defaults={'role': invitation.role},
    )
    invitation.accepted_at = timezone.now()
    invitation.save(update_fields=('accepted_at',))
    return True


def rotate_assignments(household):
    members = list(
        HouseholdMembership.objects.filter(
            household=household, role=HouseholdMembership.Role.CHILD,
        ).order_by('joined_at')
    )
    chores = list(Chore.objects.filter(household=household, assignee__isnull=True).order_by('created_at'))
    if not members:
        return 0
    for index, chore in enumerate(chores):
        chore.assignee = members[index % len(members)].user
        chore.save(update_fields=('assignee', 'updated_at'))
    return len(chores)


def generate_recurring_chores(reference_date=None):
    reference_date = reference_date or timezone.localdate()
    generated = 0
    for chore in Chore.objects.filter(recurrence__in=(Chore.Recurrence.DAILY, Chore.Recurrence.WEEKLY, Chore.Recurrence.MONTHLY)):
        if not chore.due_date or chore.due_date >= reference_date:
            continue
        days = {
            Chore.Recurrence.DAILY: 1,
            Chore.Recurrence.WEEKLY: 7,
            Chore.Recurrence.MONTHLY: 30,
        }[chore.recurrence]
        next_due = chore.due_date + timedelta(days=days)
        if Chore.objects.filter(title=chore.title, household=chore.household, due_date=next_due).exists():
            continue
        Chore.objects.create(
            title=chore.title,
            description=chore.description,
            household=chore.household,
            assignee=chore.assignee,
            due_date=next_due,
            points=chore.points,
            recurrence=chore.recurrence,
        )
        generated += 1
    return generated


def send_due_reminders(reference_date=None):
    reference_date = reference_date or timezone.localdate()
    chores = Chore.objects.filter(is_completed=False, due_date__lte=reference_date, assignee__isnull=False)
    sent = 0
    for chore in chores:
        message = f'Chore reminder: {chore.title} is due.'
        Notification.objects.get_or_create(
            user=chore.assignee,
            chore=chore,
            channel=Notification.Channel.IN_APP,
            message=message,
        )
        send_mail('Chore reminder', message, None, [chore.assignee.email], fail_silently=True)
        sent += 1
    return sent


@transaction.atomic
def complete_chore(chore, user):
    chore.is_completed = True
    chore.completed_at = timezone.now()
    chore.save(update_fields=('is_completed', 'completed_at', 'updated_at'))
    ChoreCompletion.objects.create(chore=chore, completed_by=user, points_awarded=chore.points)
    award_badges(user)


def award_badges(user):
    completed_count = ChoreCompletion.objects.filter(completed_by=user).count()
    badges = Badge.objects.filter(threshold__lte=completed_count)
    for badge in badges:
        UserBadge.objects.get_or_create(user=user, badge=badge)
    return badges.count()
