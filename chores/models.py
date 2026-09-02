from django.db import models


class Chore(models.Model):
	class Recurrence(models.TextChoices):
		ONE_TIME = 'one_time', 'One-time'
		DAILY = 'daily', 'Daily'
		WEEKLY = 'weekly', 'Weekly'
		MONTHLY = 'monthly', 'Monthly'

	title = models.CharField(max_length=200)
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
