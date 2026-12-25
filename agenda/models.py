from django.db import models, transaction
from django.utils import timezone
from finance.models import Transaction
from datetime import timedelta

# Create your models here.
class Client(models.Model):
    name = models.CharField(max_length=255, null=False)
    phone = models.CharField(max_length=50, null=False)
    created_at = models.DateField(auto_now_add=True, null=False)


    def __str__(self):
        return f"Cliente - {self.name}"


class Service(models.Model):
    name = models.CharField(max_length=255, null=False)
    duration_time = models.IntegerField(null=False)
    price = models.DecimalField(max_digits=5, decimal_places=2, null=False)


    def __str__(self):
        return f"Corte - {self.name}"


# Primeiro vai ser armazenado no banco
# Segundo é o que será mostrado no campo
GENDERS_CHOICES = [
    ("f", "Female"),
    ("m", "Male"),
    ("no info", "No info")
]
class Attendee(models.Model):
    name = models.CharField(max_length=255, null=False)
    client = models.ForeignKey(Client, null=False, on_delete=models.PROTECT)
    gender = models.CharField(
        max_length=10,
        choices=GENDERS_CHOICES,
        default="no info"
    )


    def __str__(self):
        return f"{self.name}"

# Primeiro vai ser armazenado no banco
# Segundo é o que será mostrado no campo
STATUS_CHOICES = [
    ("agendado", "Agendado"),
    ("concluido", "Concluído"),
    ("cancelado", "Cancelado")
]
SOURCE_CHOICES = [
    ("manual", "Manual"),
    ("whatsapp", "Whatsapp")
]
class Appointment(models.Model):
    attendee = models.ForeignKey(Attendee, null=False, on_delete=models.PROTECT)
    service = models.ForeignKey(Service, null=False, on_delete=models.PROTECT)
    start_at = models.DateTimeField(null=False)
    end_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default="agendado"
    )
    source = models.CharField(
        max_length=12,
        choices=SOURCE_CHOICES,
        default="manual"
    )
    created_at = models.DateTimeField(auto_now_add=True, null=False)
    canceled_at = models.DateTimeField(null=True, blank=True)


    def _calc_end_at(self):
        """
        Create end_at automatically 
        """
        self.end_at = self.start_at + timedelta(minutes=self.service.duration_time)

    def _cancel_at(self):
        """
        Create autofill at canceled_at if status is cancelado or not
        """
        if self.status == "cancelado":
            if self.canceled_at is None:
                self.canceled_at = timezone.now()
        else:
            self.canceled_at = None

    def _scheduled_to_completed(self):
        """
        Change status to concluido if end_at is past
        """
        if timezone.now() > self.end_at:
            self.status = "concluido"

    def _hour_in_workinghours(self):
        # Criar lógica para start_at estar dentro
        # dos horários de WorkingHours
        pass

    def save(self, *args, **kwargs):
        """
        Create a register at Transaction table
        Run functions
        """
        comeco = timezone.localtime(self.start_at).strftime("%Y/%m/%d - %H:%M")
        self._cancel_at()
        self._calc_end_at()
        self._scheduled_to_completed()
        with transaction.atomic():
            super().save(*args, **kwargs)

            if self.status == "concluido":
                Transaction.objects.update_or_create(
                    transaction=self,
                    defaults={
                        "amount": self.service.price,
                        "date": self.start_at,
                        "type": "receita_corte",
                        "description": f"{self.attendee.name} - {self.service.name} - {comeco} - R${self.service.price}",
                    },
                )
            else:
                Transaction.objects.filter(transaction=self).delete()

    def __str__(self):
        comeco = timezone.localtime(self.start_at).strftime("%Y/%m/%d - %H:%M")
        return f"""{self.attendee.name} -  {comeco} - {self.status}"""


class ScheduleException(models.Model):
    date = models.DateField(null=False)
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)

    # Criar lógica para que o start_time seja
    # sempre menor que o end_time

    # Criar lógica para criar horários que não podem 
    # bater com o mesmo horário que existe no WorkingHour


# Primeiro vai ser armazenado no banco
# Segundo é o que será mostrado no campo
WEEKDAY_CHOICES = [
    ("quinta", "Quinta-Feira"),
    ("sexta", "Sexta-Feira"),
    ("sabado", "Sábado"),
    ("domingo", "Domingo")
]
class WorkingHour(models.Model):
    weekday = models.CharField(
        max_length=20,
        choices=WEEKDAY_CHOICES,
        null=False
    )
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)


    def __str__(self):
        start = self.start_time.strftime("%H:%M")
        end = self.end_time.strftime("%H:%M")
        return f"{self.weekday} - {start} até {end}"