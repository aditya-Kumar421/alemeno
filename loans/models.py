from django.db import models


class Loan(models.Model):
    customer = models.ForeignKey('users.Customer', on_delete=models.CASCADE, related_name='loans')
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2)
    tenure = models.IntegerField()  # in months
    monthly_installment = models.DecimalField(max_digits=10, decimal_places=2)
    loan_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_on_time = models.BooleanField(null=True, blank=True)

    @property
    def repayments_left(self):
        """Number of EMIs left (simplified; assumes no payments yet)."""
        if not self.loan_approved:
            return 0
        return self.tenure  

    @property
    def is_fully_repaid(self):
        """Check if loan is fully repaid."""
        return self.repayments_left <= 0

    def __str__(self):
        return f"Loan {self.id} for {self.customer.name}"

class EMI(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='emis')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    paid = models.BooleanField(default=False)
    paid_on_time = models.BooleanField(null=True, blank=True)

    def __str__(self):
        return f"EMI for Loan {self.loan.id} - Due {self.due_date}"