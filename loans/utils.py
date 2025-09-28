from decimal import Decimal, ROUND_HALF_UP
from django.db.models import Count, Sum
from .models import Loan
from users.models import Customer
from datetime import datetime

def calculate_credit_score(customer_id, monthly_income, approved_limit):
    """Calculate credit score based on historical loan data in database."""
    try:
        customer = Customer.objects.get(id=customer_id)
        loans = customer.loans.all()

        if not loans.exists():
            return 11

        # i. Past Loans paid on time (percentage * 20 points)
        paid_on_time_count = loans.filter(paid_on_time=True).count()
        total_loans = loans.count()
        on_time_pct = (paid_on_time_count / total_loans * 100) if total_loans > 0 else 0
        on_time_score = on_time_pct * 0.2

        # ii. No of loans taken in past (inverse: max 100 - 20 per loan, *20 points)
        num_loans = total_loans
        num_loans_score = max(0, 100 - (num_loans * 20)) * 0.2

        # iii. Loan activity in current year (inverse: max 100 - 30 per activity, *20 points)
        current_year = datetime.now().year
        activity = loans.filter(created_at__year=current_year).count()
        activity_score = max(0, 100 - (activity * 30)) * 0.2

        # iv. Loan approved volume (scale to 100, *20 points)
        volume = loans.aggregate(total=Sum('loan_amount'))['total'] or 0
        volume_score = min(100, float(volume) / 10000) * 0.2  # Adjust scaling as needed

        # v. Sum current loans > approved limit? Score = 0
        sum_current_loans = customer.get_sum_current_loans()
        if sum_current_loans > approved_limit:
            return 0

        credit_score = on_time_score + num_loans_score + activity_score + volume_score
        return round(credit_score)
    except Customer.DoesNotExist:
        return 0

def get_interest_rate_slab(credit_score):
    """Get minimum interest rate based on credit score slab."""
    if credit_score > 50:
        return 0  # No min, approve as is
    elif credit_score > 30:
        return 12
    elif credit_score > 10:
        return 16
    else:
        return float('inf')  # Reject

def calculate_monthly_emi(loan_amount, interest_rate, tenure):
    """Calculate EMI using formula: EMI = P * r * (1+r)^n / ((1+r)^n - 1)"""
    if tenure == 0:
        return Decimal('0')
    p = Decimal(str(loan_amount))
    r = Decimal(str(interest_rate)) / Decimal('100') / Decimal('12')
    n = tenure
    try:
        emi = p * r * (Decimal('1') + r) ** n / ((Decimal('1') + r) ** n - Decimal('1'))
        return (emi * Decimal('100')).to_integral_value(rounding=ROUND_HALF_UP) / Decimal('100')
    except ZeroDivisionError:
        return Decimal('0')