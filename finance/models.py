from django.db import models

# Create your models here.
# Primeiro vai ser armazenado no banco
# Segundo é o que será mostrado no campo
NAME_CHOICES = [
    ("aluguel", "Aluguel"),
    ("produtos", "Produtos"),
    ("agua", "Água"),
    ("energia", "Energia"),
    ("outros", "Outros")
]
class ExpenseCategory(models.Model):
    name = models.CharField(
        max_length=10,
        choices=NAME_CHOICES,
        null=False
    )


    def __str__(self):
        return f"{self.name}"


# Primeiro vai ser armazenado no banco
# Segundo é o que será mostrado no campo
TYPE_CHOICES = [
    ("receita_corte","Receita Corte"),
    ("receita_consumo", "Receita Consumo"),
    ("despesa", "Despesa")
]
class Transaction(models.Model):
    amount = models.DecimalField(max_digits=8, decimal_places=3, null=False)
    date = models.DateField(null=False)
    type = models.CharField(
        max_length=18,
        choices=TYPE_CHOICES
    )
    transaction = models.ForeignKey("agenda.Appointment", null=True, on_delete=models.PROTECT)
    description = models.CharField(max_length=255, null=False)
    expence = models.ForeignKey(ExpenseCategory, null=True, on_delete=models.PROTECT)


    # Se selecionar expense, obrigatoriamente
    # type vai ser despesa

    # Se selecionar qualquer tipo de receita
    # expence obrigatoriamente vai ser null
    def __str__(self):
        return f"{self.description}"