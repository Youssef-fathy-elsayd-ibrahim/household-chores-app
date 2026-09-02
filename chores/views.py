from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ChoreForm
from .models import Chore, ChoreCompletion, Household, HouseholdInvitation, HouseholdMembership, Notification
from .services import accept_invitation, complete_chore, household_for_user, invite_member, rotate_assignments


def chore_list(request):
	status = request.GET.get('status', 'pending')
	household = household_for_user(request.user) if request.user.is_authenticated else None
	chores = Chore.objects.filter(household=household) if household else Chore.objects.filter(household__isnull=True)
	if status == 'completed':
		chores = chores.filter(is_completed=True)
	elif status == 'all':
		pass
	else:
		status = 'pending'
		chores = chores.filter(is_completed=False)
	return render(request, 'chores/chore_list.html', {'chores': chores, 'status': status})


@login_required
def chore_create(request):
	if request.method == 'POST':
		form = ChoreForm(request.POST)
		if form.is_valid():
			chore = form.save(commit=False)
			chore.household = household_for_user(request.user)
			chore.save()
			return redirect('chores:list')
	else:
		form = ChoreForm()
	return render(request, 'chores/chore_form.html', {'form': form})


@login_required
def chore_complete(request, pk):
	if request.method != 'POST':
		return HttpResponseForbidden('Completion requires a POST request.')
	chore = get_object_or_404(Chore, pk=pk)
	if chore.household_id and not HouseholdMembership.objects.filter(
		household_id=chore.household_id, user=request.user,
	).exists() and not request.user.is_staff:
		return HttpResponseForbidden('You cannot complete this chore.')
	if chore.assignee_id and chore.assignee_id != request.user.id and not request.user.is_staff:
		return HttpResponseForbidden('You cannot complete this chore.')
	complete_chore(chore, request.user)
	return redirect('chores:list')


@login_required
def household_setup(request):
	household = get_or_create_user_household(request.user)
	return redirect('chores:list')


@login_required
def invite_create(request):
	household = get_or_create_user_household(request.user)
	if request.method == 'POST':
		invite_member(household, request.POST.get('email', '').strip())
		return redirect('chores:list')
	return render(request, 'chores/invite_form.html', {'household': household})


@login_required
def invitation_accept(request, token):
	invitation = get_object_or_404(HouseholdInvitation, token=token)
	accept_invitation(invitation, request.user)
	return redirect('chores:list')


@login_required
def rotate_chore_assignments(request):
	household = get_or_create_user_household(request.user)
	if request.method == 'POST':
		rotate_assignments(household)
	return redirect('chores:list')


@login_required
def progress(request):
	completed = ChoreCompletion.objects.filter(completed_by=request.user).select_related('chore')
	notifications = Notification.objects.filter(user=request.user).order_by('-created_at')[:20]
	return render(request, 'chores/progress.html', {
		'completed_chores': completed,
		'notifications': notifications,
		'badges': request.user.badges.select_related('badge'),
	})


def signup(request):
	if request.method == 'POST':
		form = UserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			login(request, user)
			return redirect('chores:setup')
	else:
		form = UserCreationForm()
	return render(request, 'registration/signup.html', {'form': form})


def google_login(request):
	return render(request, 'registration/google_login.html')


def get_or_create_user_household(user):
	household, _ = Household.objects.get_or_create(
		owner=user,
		defaults={'name': f"{user.username}'s household"},
	)
	HouseholdMembership.objects.get_or_create(
		household=household,
		user=user,
		defaults={'role': HouseholdMembership.Role.PARENT},
	)
	return household
