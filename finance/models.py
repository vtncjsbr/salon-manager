from django.db import models
from django.core.exceptions import ValidationError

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
    """
    Table to store types of expense

    name = Names of expenses
    """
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
    """
    Table to store transactions like income or expense

    amount = Quantity of the value, always positive
    date = Date of when happened the transaction
    type = Store the types of income or if is a expense
    transaction = FK of table agenta.Appointment, if Transaction not from receita_corte then is NULL
    description = Description about the transaction. Auto complete if is an Appointment
    expense = FK of table ExpenseCategory. If type is not despesa, then NULL
    """
    amount = models.DecimalField(max_digits=8, decimal_places=3, null=False)
    date = models.DateField(null=False)
    type = models.CharField(
        max_length=18,
        choices=TYPE_CHOICES
    )
    transaction = models.ForeignKey("agenda.Appointment", null=True, blank=True, on_delete=models.PROTECT)
    description = models.CharField(max_length=255, null=False)
    expense = models.ForeignKey(ExpenseCategory, null=True, blank=True, on_delete=models.PROTECT)


    def _expense_blank(self):
        """
        Create rules to expense and type when is despesa
        """
        if self.expense:
            self.type = 'despesa'

        if self.type == 'despesa' and self.expense is None:
            raise ValidationError("Escolha a categoria de despesa")

    def _transaction_expense(self):
        """
        Create rule for transaction to be invalid if type == despesa and transaction is not None
        """
        if self.type == 'despesa' and self.transaction != None:
            raise ValidationError("Não pode ter um corte como despesa")

    def _transaction_consumption(self):
        """
        Create rule for transaction to be invalid if type == receita_consumo and transaction is not None
        """
        if self.type == 'receita_consumo' and self.transaction != None:
            raise ValidationError("Não pode ter um corte como receita de consumo")

    def _income_blank(self):
        """
        Create autofill for expense to NULL if type is income
        """
        if self.type == 'receita_corte' or self.type == 'receita_consumo':
            self.expense = None

    def clean(self):
        super().clean()

        self._expense_blank()
        self._transaction_expense()
        self._transaction_consumption()

    def save(self, *args, **kwargs):
        self.full_clean()

        self._income_blank()

        super().save(*args, **kwargs)

        
    def __str__(self):
        return f"{self.description}"