from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ChoreForm
from .models import Chore


def chore_list(request):
	status = request.GET.get('status', 'pending')
	chores = Chore.objects.all()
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
			form.save()
			return redirect('chores:list')
	else:
		form = ChoreForm()
	return render(request, 'chores/chore_form.html', {'form': form})


@login_required
def chore_complete(request, pk):
	if request.method != 'POST':
		return HttpResponseForbidden('Completion requires a POST request.')
	chore = get_object_or_404(Chore, pk=pk)
	if chore.assignee_id and chore.assignee_id != request.user.id and not request.user.is_staff:
		return HttpResponseForbidden('You cannot complete this chore.')
	chore.is_completed = True
	chore.completed_at = timezone.now()
	chore.save(update_fields=('is_completed', 'completed_at', 'updated_at'))
	return redirect('chores:list')
