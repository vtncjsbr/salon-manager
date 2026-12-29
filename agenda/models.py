from django.db import models, transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from finance.models import Transaction
from datetime import timedelta

# Create your models here.
class Client(models.Model):
    """
    Table to store people who contact the salon to schedule haircuts.

    name = Name of the person making the contact
    phone = WhatsApp phone number of the person who made the contact
    created_at = Date and time of the first contact

    It is used as the PK of the Attendee table, which is itself a PK in the Appointment table.
    """
    name = models.CharField(max_length=255, null=False)
    phone = models.CharField(max_length=50, null=False)
    created_at = models.DateField(auto_now_add=True, null=False)


    def __str__(self):
        return f"Cliente - {self.name}"


class Service(models.Model):
    """
    Tabela to store the available haircuts

    name = Name of the haircut
    duration_time = Haircut duration
    price = Haircut price

    It is used as the PK of the Appointment table.
    """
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
    """
    Table to store the person who will receive the haircut.

    name = Name of the person receiving the haircut
    client = FK to the Client table, linking an Attendee to a Client at all times
    gender = Gender of the person receiving the haircut, defaults to 'no info'

    It is used as the PK of the Appointment table.
    """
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
    """
    Table to store the appointment schedule.

    attendee = FK to the Attendee table, used to retrieve information from Attendee and Client
    service = FK to the Service table
    start_at = Scheduled start time of the haircut
    end_at = Appointment end time, automatically populated based on the selected service
    status = Indicates whether the appointment is scheduled, canceled, or completed
    source = Indicates whether the appointment was scheduled manually or through the WhatsApp bot
    created_at = Date and time when the record was created
    canceled_at = Date and time when the appointment was canceled; defaults to null 
    """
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
        if timezone.now() > self.end_at and self.status == "agendado":
            self.status = "concluido"

    @classmethod
    def complete_past_appointments(cls):
        """
        Update status from agendado to concluido if end_at is past comparing to now

        It will be triggered via CRON on a Linux-based EC2 instance.
        """
        pendentes = cls.objects.filter(
            status='agendado',
            end_at__lt=timezone.now(),
        )

        for corte in pendentes:
            corte.status = 'concluido'
            corte.save()

    def _hour_in_workinghours(self):
        """
        Raise errors if date or hour is invalid
        """
        dias = {0: "segunda", 1: "terca", 2: "quarta", 3: "quinta", 4: "sexta", 5: "sabado", 6: "domingo"}

        inicio = timezone.localtime(self.start_at)
        fim = timezone.localtime(self.end_at)
        dia = dias.get(inicio.weekday())

        expediente = WorkingHour.objects.filter(weekday=dia).first() 

        if dia not in WorkingHour.objects.values_list('weekday', flat=True):  # não existe expediente
            raise ValidationError("O salão não abre nesse dia.")

        if inicio.time() < expediente.start_time or fim.time() > expediente.end_time:
            raise ValidationError("Horário fora do expediente.")

        if self.pk is None and self.start_at < timezone.now():
            raise ValidationError("Não é possível agendar no passado.")

    def _create_transaction(self):
        """
        Create or delete a register at Transaction table
        """
        comeco = timezone.localtime(self.start_at).strftime("%Y/%m/%d - %H:%M")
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

    def _restriction_hour(self):
        """
        Filter and prevent appointments from being booked for overlapping time slots.
        """
        # __lt significa "menor que" 
        # __gt, "maior que"
        conflito = Appointment.objects.filter(
            start_at__lt=self.end_at,
            end_at__gt=self.start_at
        ).exclude(pk=self.pk).exclude(status="cancelado")

        if conflito.exists():
            raise ValidationError("Já existe um corte nesse horário")

    def clean(self):
        super().clean()

        if self.start_at and self.service_id:
            self._calc_end_at()
            self._hour_in_workinghours()
            self._restriction_hour()

    def save(self, *args, **kwargs): 
        self.full_clean()

        self._cancel_at()
        self._scheduled_to_completed()
        with transaction.atomic():
            super().save(*args, **kwargs)
            self._create_transaction()
            

    def __str__(self):
        comeco = timezone.localtime(self.start_at).strftime("%Y/%m/%d - %H:%M")
        return f"""{self.attendee.name} -  {comeco} - {self.status}"""


class ScheduleException(models.Model):
    """
    Table to store additional dates for haircut appointments.

    date = Date when appointments become available
    start_time = Time when appointments start
    end_time = Time when appointments stop being available
    """
    date = models.DateField(null=False)
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)


    def _restriction_time(self):
        """
        Prevent the opening time from being later than the closing time.
        """
        if self.start_time > self.end_time:
            raise ValidationError("Abertura deve ser menor que o fechamento")

    def _restriction_appointment(self):
        """
        Prevent a new date from being added if it already exists in either the WorkingHour or ScheduleException table.
        """
        dias = {0: "segunda", 1: "terca", 2: "quarta", 3: "quinta", 4: "sexta", 5: "sabado", 6: "domingo"}
        dia = dias.get(self.date.weekday())

        # Proibir dias novos baseado tanto em WorkingHour
        # quanto em ScheduleException

        if dia not in WorkingHour.objects.values_list('weekday', flat=True):
            print('Dia diferente de WorkingHour, permitido')
        else:
            raise ValidationError(f"Data no dia {dia} não permitido")


    def clean(self):
        super().clean()

        if self.start_time and self.end_time and self.date:
            self._restriction_time()
            self._restriction_appointment()
        
    def save(self, *args, **kwargs):
        self.full_clean()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.date} - {self.start_time} - {self.end_time}"


# Primeiro vai ser armazenado no banco
# Segundo é o que será mostrado no campo
WEEKDAY_CHOICES = [
    ("segunda", "Segunda-Feira"),
    ("terca", "Terça-Feira"),
    ("quarta", "Quarta-Feira"),
    ("quinta", "Quinta-Feira"),
    ("sexta", "Sexta-Feira"),
    ("sabado", "Sábado"),
    ("domingo", "Domingo")
]
class WorkingHour(models.Model):
    """
    Table to store regular working days and hours.

    weekday = Day of the week
    start_time = Time when appointments become available
    end_time = Time when appointments stop being available
    """
    weekday = models.CharField(
        max_length=20,
        choices=WEEKDAY_CHOICES,
        null=False,
        unique=True
    )
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)


    def __str__(self):
        start = self.start_time.strftime("%H:%M")
        end = self.end_time.strftime("%H:%M")
        return f"{self.weekday} - {start} até {end}"