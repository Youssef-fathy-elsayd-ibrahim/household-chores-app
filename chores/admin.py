from django.contrib import admin

from .models import Chore


@admin.register(Chore)
class ChoreAdmin(admin.ModelAdmin):
	list_display = ('title', 'assignee', 'due_date', 'is_completed', 'points', 'recurrence')
	list_filter = ('is_completed', 'recurrence')
	search_fields = ('title', 'description')
	fieldsets = (
		(None, {'fields': ('title', 'description', 'assignee')}),
		('Schedule', {'fields': ('due_date', 'recurrence')}),
		('Progress', {'fields': ('is_completed', 'completed_at', 'points')}),
	)
