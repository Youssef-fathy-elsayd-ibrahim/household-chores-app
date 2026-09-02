from django.core.management.base import BaseCommand

from chores.services import generate_recurring_chores, send_due_reminders


class Command(BaseCommand):
    help = 'Generate recurring chores and send due reminders.'

    def handle(self, *args, **options):
        generated = generate_recurring_chores()
        reminded = send_due_reminders()
        self.stdout.write(self.style.SUCCESS(f'Generated {generated} chores and sent {reminded} reminders.'))
