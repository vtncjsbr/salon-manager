from django.core.management.base import BaseCommand
from agenda.models import Appointment


class Command(BaseCommand):
    help = "Conclui os cortes cujo horário já passou"

    def handle(self, *args, **options):
        Appointment.complete_past_appointments()
        self.stdout.write("Rotina executada.")