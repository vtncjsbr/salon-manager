from django.db import models, transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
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
        if timezone.now() > self.end_at and self.status == "agendado":
            self.status = "concluido"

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

    # Criar uma regra que um horário
    # marcado não pode ter outro no mesmo horário.
    # Um corte não pode ocupar o mesmo
    # tempo que outro corte

    def clean(self):
        super().clean()

        if self.start_at and self.service_id:
            self._calc_end_at()
            self._hour_in_workinghours()

    def save(self, *args, **kwargs):
        """
        Run functions above
        """
        try: 
            self.full_clean()
        except ValidationError as error:
            print(error)
            raise

        self._cancel_at()
        self._calc_end_at()
        self._scheduled_to_completed()
        with transaction.atomic():
            super().save(*args, **kwargs)
            self._create_transaction()
            

    def __str__(self):
        comeco = timezone.localtime(self.start_at).strftime("%Y/%m/%d - %H:%M")
        return f"""{self.attendee.name} -  {comeco} - {self.status}"""


class ScheduleException(models.Model):
    date = models.DateField(null=False)
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)


    def _restriction_time(self):
        if self.start_time > self.end_time:
            raise ValidationError("Abertura deve ser menor que o fechamento")

    def _restriction_appointment(self):
        dias = {0: "segunda", 1: "terca", 2: "quarta", 3: "quinta", 4: "sexta", 5: "sabado", 6: "domingo"}
        dia = dias.get(self.date.weekday())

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
    weekday = models.CharField(
        max_length=20,
        choices=WEEKDAY_CHOICES,
        null=False,
        unique=True
    )
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)

    # Tornar cada weekday um
    # valor unico


    def __str__(self):
        start = self.start_time.strftime("%H:%M")
        end = self.end_time.strftime("%H:%M")
        return f"{self.weekday} - {start} até {end}"