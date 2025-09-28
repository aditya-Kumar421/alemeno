from django.db import models
from decimal import Decimal
from django.db.models import Sum
import math

class Customer(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    age = models.IntegerField()
    monthly_income = models.IntegerField()
    approved_limit = models.IntegerField(editable=False)
    phone_number = models.BigIntegerField()  # Using BigIntegerField for phone numbers

    def save(self, *args, **kwargs):
        # Calculate approved_limit = 36 * monthly_salary (rounded to nearest lakh)
        self.approved_limit = round(self.monthly_income * 36, -5)  # -5 rounds to nearest lakh
        super().save(*args, **kwargs)

    @property
    def name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.name

    # Sum of monthly EMIs for currently active (approved) loans
    def get_sum_current_emis(self) -> Decimal:
        total = self.loans.filter(loan_approved=True).aggregate(total=Sum('monthly_installment'))['total']
        return total if isinstance(total, Decimal) else (Decimal(str(total)) if total is not None else Decimal('0'))

    # Sum of principal amounts for currently active (approved) loans
    def get_sum_current_loans(self) -> Decimal:
        total = self.loans.filter(loan_approved=True).aggregate(total=Sum('loan_amount'))['total']
        return total if isinstance(total, Decimal) else (Decimal(str(total)) if total is not None else Decimal('0'))