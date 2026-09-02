from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from uuid import uuid4


User = get_user_model()


class Household(models.Model):
	name = models.CharField(max_length=120)
	owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name='owned_household')
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return self.name


class HouseholdMembership(models.Model):
	class Role(models.TextChoices):
		PARENT = 'parent', 'Parent'
		CHILD = 'child', 'Child'

	household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='memberships')
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='household_memberships')
	role = models.CharField(max_length=10, choices=Role.choices)
	joined_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		constraints = [models.UniqueConstraint(fields=('household', 'user'), name='unique_household_member')]


class HouseholdInvitation(models.Model):
	household = models.ForeignKey(Household, on_delete=models.CASCADE, related_name='invitations')
	email = models.EmailField()
	role = models.CharField(max_length=10, choices=HouseholdMembership.Role.choices)
	token = models.UUIDField(default=uuid4, unique=True, editable=False)
	accepted_at = models.DateTimeField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)

	@property
	def is_accepted(self):
		return self.accepted_at is not None


class Chore(models.Model):
	class Recurrence(models.TextChoices):
		ONE_TIME = 'one_time', 'One-time'
		DAILY = 'daily', 'Daily'
		WEEKLY = 'weekly', 'Weekly'
		MONTHLY = 'monthly', 'Monthly'

	title = models.CharField(max_length=200)
	household = models.ForeignKey(Household, on_delete=models.CASCADE, null=True, blank=True, related_name='chores')
	description = models.TextField(blank=True)
	assignee = models.ForeignKey(
		'auth.User',
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='assigned_chores',
	)
	due_date = models.DateField(null=True, blank=True)
	is_completed = models.BooleanField(default=False)
	completed_at = models.DateTimeField(null=True, blank=True)
	points = models.PositiveIntegerField(default=0)
	recurrence = models.CharField(
		max_length=10,
		choices=Recurrence.choices,
		default=Recurrence.ONE_TIME,
	)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['is_completed', 'due_date', 'title']

	def __str__(self):
		return self.title


class ChoreCompletion(models.Model):
	chore = models.ForeignKey(Chore, on_delete=models.CASCADE, related_name='completion_history')
	completed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='chore_completions')
	completed_at = models.DateTimeField(default=timezone.now)
	points_awarded = models.PositiveIntegerField(default=0)


class Notification(models.Model):
	class Channel(models.TextChoices):
		IN_APP = 'in_app', 'In-app'
		EMAIL = 'email', 'Email'

	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
	chore = models.ForeignKey(Chore, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
	channel = models.CharField(max_length=10, choices=Channel.choices)
	message = models.CharField(max_length=255)
	read_at = models.DateTimeField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)


class Badge(models.Model):
	code = models.CharField(max_length=50, unique=True)
	name = models.CharField(max_length=100)
	description = models.CharField(max_length=255)
	threshold = models.PositiveIntegerField(default=1)


class UserBadge(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='badges')
	badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name='awards')
	awarded_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		constraints = [models.UniqueConstraint(fields=('user', 'badge'), name='unique_user_badge')]
