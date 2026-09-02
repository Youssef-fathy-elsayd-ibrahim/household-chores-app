from django.contrib import admin
from django.test import TestCase
from django.urls import reverse

from django.contrib.auth import get_user_model

from .forms import ChoreForm
from .models import Chore


class ChoreModelTests(TestCase):
	def test_chore_uses_expected_defaults(self):
		chore = Chore.objects.create(title='Wash dishes')

		self.assertEqual(chore.description, '')
		self.assertIsNone(chore.assignee)
		self.assertIsNone(chore.due_date)
		self.assertFalse(chore.is_completed)
		self.assertIsNone(chore.completed_at)
		self.assertEqual(chore.points, 0)
		self.assertEqual(chore.recurrence, Chore.Recurrence.ONE_TIME)

	def test_chore_can_have_an_assignee(self):
		user = get_user_model().objects.create_user(username='sam')
		chore = Chore.objects.create(title='Take out trash', assignee=user)

		self.assertEqual(chore.assignee, user)
		self.assertEqual(str(chore), 'Take out trash')

	def test_chores_are_ordered_by_completion_then_due_date_and_title(self):
		completed = Chore.objects.create(title='A completed chore', is_completed=True)
		due_later = Chore.objects.create(title='B chore', due_date='2026-09-03')
		due_soon = Chore.objects.create(title='A chore', due_date='2026-09-02')

		self.assertEqual(list(Chore.objects.all()), [due_soon, due_later, completed])


class ChoreAdminTests(TestCase):
	def test_chore_is_registered_with_expected_admin_options(self):
		chore_admin = admin.site._registry[Chore]

		self.assertEqual(
			chore_admin.list_display,
			('title', 'assignee', 'due_date', 'is_completed', 'points', 'recurrence'),
		)
		self.assertEqual(chore_admin.list_filter, ('is_completed', 'recurrence'))
		self.assertEqual(chore_admin.search_fields, ('title', 'description'))

	def setUp(self):
		self.admin_user = get_user_model().objects.create_superuser(
			username='admin', password='test-password', email='admin@example.com',
		)
		self.client.force_login(self.admin_user)

	def test_admin_can_create_edit_and_delete_a_chore(self):
		add_url = reverse('admin:chores_chore_add')
		response = self.client.post(add_url, {
			'title': 'Clean kitchen',
			'description': 'Wipe the counters.',
			'assignee': '',
			'due_date': '2026-09-05',
			'points': 5,
			'recurrence': Chore.Recurrence.WEEKLY,
			'is_completed': '',
			'completed_at': '',
		})
		self.assertEqual(response.status_code, 302)

		chore = Chore.objects.get(title='Clean kitchen')
		change_url = reverse('admin:chores_chore_change', args=[chore.pk])
		response = self.client.post(change_url, {
			'title': 'Clean kitchen thoroughly',
			'description': chore.description,
			'assignee': '',
			'due_date': '2026-09-05',
			'points': 10,
			'recurrence': Chore.Recurrence.WEEKLY,
			'is_completed': '',
			'completed_at': '',
		})
		self.assertEqual(response.status_code, 302)
		self.assertTrue(Chore.objects.filter(title='Clean kitchen thoroughly').exists())

		delete_url = reverse('admin:chores_chore_delete', args=[chore.pk])
		response = self.client.post(delete_url, {'post': 'yes'})
		self.assertEqual(response.status_code, 302)
		self.assertFalse(Chore.objects.filter(pk=chore.pk).exists())

	def test_admin_can_search_and_filter_chores(self):
		Chore.objects.create(title='Vacuum living room', description='Weekly task')
		Chore.objects.create(title='Wash windows', is_completed=True)
		changelist_url = reverse('admin:chores_chore_changelist')

		search_response = self.client.get(changelist_url, {'q': 'Vacuum'})
		self.assertContains(search_response, 'Vacuum living room')
		self.assertNotContains(search_response, 'Wash windows')

		filter_response = self.client.get(changelist_url, {'is_completed__exact': '1'})
		self.assertContains(filter_response, 'Wash windows')
		self.assertNotContains(filter_response, 'Vacuum living room')


class ChoreFormTests(TestCase):
	def test_form_accepts_each_recurrence_option(self):
		for recurrence in Chore.Recurrence.values:
			form = ChoreForm(data={'title': 'Sweep floor', 'recurrence': recurrence, 'points': 1})
			self.assertTrue(form.is_valid(), form.errors)

	def test_form_rejects_negative_points(self):
		form = ChoreForm(data={'title': 'Sweep floor', 'points': -1})

		self.assertFalse(form.is_valid())
		self.assertIn('points', form.errors)

	def test_form_rejects_invalid_due_date(self):
		form = ChoreForm(data={'title': 'Sweep floor', 'due_date': 'not-a-date'})

		self.assertFalse(form.is_valid())
		self.assertIn('due_date', form.errors)


class ChoreViewTests(TestCase):
	def setUp(self):
		self.user = get_user_model().objects.create_user(username='parent')
		self.other_user = get_user_model().objects.create_user(username='child')

	def test_list_shows_pending_chores_by_default(self):
		pending = Chore.objects.create(title='Clean kitchen')
		Chore.objects.create(title='Finished laundry', is_completed=True)

		response = self.client.get(reverse('chores:list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, pending.title)
		self.assertNotContains(response, 'Finished laundry')

	def test_list_can_show_completed_chores(self):
		Chore.objects.create(title='Finished laundry', is_completed=True)

		response = self.client.get(reverse('chores:list'), {'status': 'completed'})

		self.assertContains(response, 'Finished laundry')

	def test_list_can_show_all_chores(self):
		Chore.objects.create(title='Clean kitchen')
		Chore.objects.create(title='Finished laundry', is_completed=True)

		response = self.client.get(reverse('chores:list'), {'status': 'all'})

		self.assertContains(response, 'Clean kitchen')
		self.assertContains(response, 'Finished laundry')

	def test_invalid_status_filter_defaults_to_pending(self):
		Chore.objects.create(title='Clean kitchen')
		Chore.objects.create(title='Finished laundry', is_completed=True)

		response = self.client.get(reverse('chores:list'), {'status': 'unknown'})

		self.assertContains(response, 'Clean kitchen')
		self.assertNotContains(response, 'Finished laundry')

	def test_empty_list_shows_empty_state(self):
		response = self.client.get(reverse('chores:list'))

		self.assertContains(response, 'No chores found.')

	def test_create_page_requires_login(self):
		response = self.client.get(reverse('chores:create'))

		self.assertEqual(response.status_code, 302)
		self.assertIn('/accounts/login/', response.url)

	def test_authenticated_user_can_create_a_chore(self):
		self.client.force_login(self.user)

		response = self.client.post(reverse('chores:create'), {
			'title': 'Water plants',
			'description': 'Use the blue watering can.',
			'assignee': self.other_user.pk,
			'due_date': '2026-09-05',
			'points': 5,
			'recurrence': Chore.Recurrence.WEEKLY,
		})

		self.assertRedirects(response, reverse('chores:list'))
		chore = Chore.objects.get(title='Water plants')
		self.assertEqual(chore.assignee, self.other_user)
		self.assertEqual(chore.points, 5)

	def test_invalid_chore_submission_stays_on_form(self):
		self.client.force_login(self.user)

		response = self.client.post(reverse('chores:create'), {'description': 'Missing title'})

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'This field is required.')

	def test_assignee_can_complete_a_chore(self):
		chore = Chore.objects.create(title='Feed cat', assignee=self.user)
		self.client.force_login(self.user)

		response = self.client.post(reverse('chores:complete', args=[chore.pk]))

		self.assertRedirects(response, reverse('chores:list'))
		chore.refresh_from_db()
		self.assertTrue(chore.is_completed)
		self.assertIsNotNone(chore.completed_at)

	def test_other_user_cannot_complete_an_assigned_chore(self):
		chore = Chore.objects.create(title='Feed cat', assignee=self.user)
		self.client.force_login(self.other_user)

		response = self.client.post(reverse('chores:complete', args=[chore.pk]))

		self.assertEqual(response.status_code, 403)
		chore.refresh_from_db()
		self.assertFalse(chore.is_completed)

	def test_completion_requires_login(self):
		chore = Chore.objects.create(title='Feed cat')

		response = self.client.post(reverse('chores:complete', args=[chore.pk]))

		self.assertEqual(response.status_code, 302)
		self.assertIn('/accounts/login/', response.url)

	def test_invite_page_creates_household_when_parent_has_not_set_one_up(self):
		self.client.force_login(self.user)

		response = self.client.get(reverse('chores:invite'))

		self.assertEqual(response.status_code, 200)
		self.assertTrue(self.user.owned_household.memberships.filter(user=self.user).exists())

	def test_rotate_assignments_does_not_return_not_found_without_household(self):
		self.client.force_login(self.user)

		response = self.client.post(reverse('chores:rotate'))

		self.assertRedirects(response, reverse('chores:list'))
		self.assertTrue(self.user.owned_household.memberships.filter(user=self.user).exists())

	def test_unassigned_chore_can_be_completed_by_any_authenticated_user(self):
		chore = Chore.objects.create(title='Clean porch')
		self.client.force_login(self.other_user)

		response = self.client.post(reverse('chores:complete', args=[chore.pk]))

		self.assertRedirects(response, reverse('chores:list'))
		chore.refresh_from_db()
		self.assertTrue(chore.is_completed)

	def test_get_cannot_complete_a_chore(self):
		chore = Chore.objects.create(title='Clean porch', assignee=self.user)
		self.client.force_login(self.user)

		response = self.client.get(reverse('chores:complete', args=[chore.pk]))

		self.assertEqual(response.status_code, 403)
		chore.refresh_from_db()
		self.assertFalse(chore.is_completed)

	def test_staff_user_can_complete_another_users_chore(self):
		staff_user = get_user_model().objects.create_user(username='staff', is_staff=True)
		chore = Chore.objects.create(title='Clean porch', assignee=self.user)
		self.client.force_login(staff_user)

		response = self.client.post(reverse('chores:complete', args=[chore.pk]))

		self.assertRedirects(response, reverse('chores:list'))
		chore.refresh_from_db()
		self.assertTrue(chore.is_completed)

	def test_completion_returns_not_found_for_missing_chore(self):
		self.client.force_login(self.user)

		response = self.client.post(reverse('chores:complete', args=[999]))

		self.assertEqual(response.status_code, 404)

	def test_list_renders_csrf_token_for_completion(self):
		Chore.objects.create(title='Clean porch')

		response = self.client.get(reverse('chores:list'))

		self.assertContains(response, 'name="csrfmiddlewaretoken"')
