from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Loan
from .serializers import (
    LoanEligibilitySerializer, LoanCreateSerializer,
    LoanDetailSerializer, CustomerLoansSerializer
)
from users.models import Customer
from users.serializers import CustomerSerializer
from decimal import Decimal, ROUND_HALF_UP
from .utils import calculate_credit_score, get_interest_rate_slab, calculate_monthly_emi


class CheckEligibilityView(APIView):
    def post(self, request):
        serializer = LoanEligibilitySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        customer_id = serializer.validated_data['customer_id']
        loan_amount = serializer.validated_data['loan_amount']
        interest_rate = serializer.validated_data['interest_rate']
        tenure = serializer.validated_data['tenure']

        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found."}, status=status.HTTP_404_NOT_FOUND)

        credit_score = calculate_credit_score(customer_id, customer.monthly_income, customer.approved_limit)
        min_interest = get_interest_rate_slab(credit_score)
        corrected_interest_rate = max(interest_rate, min_interest) if min_interest != float('inf') else interest_rate

        # Check sum of EMIs > 50% monthly income
        sum_emis = customer.get_sum_current_emis()
        proposed_emi = calculate_monthly_emi(loan_amount, corrected_interest_rate, tenure)
        approval = False
        message = None

        if sum_emis + proposed_emi > customer.monthly_income * Decimal('0.5'):
            message = "Sum of EMIs exceeds 50% of monthly income."
        elif credit_score <= 10 or min_interest == float('inf'):
            message = "Credit score too low."
        else:
            approval = True

        response_data = {
            'customer_id': customer_id,
            'approval': approval,
            'interest_rate': float(interest_rate),
            'corrected_interest_rate': float(corrected_interest_rate),
            'tenure': tenure,
            'monthly_installment': float(proposed_emi),
        }
        if not approval:
            response_data['message'] = message

        return Response(response_data, status=status.HTTP_200_OK)

class CreateLoanView(APIView):
    def post(self, request):
        serializer = LoanCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        customer_id = serializer.validated_data['customer_id']
        loan_amount = serializer.validated_data['loan_amount']
        interest_rate = serializer.validated_data['interest_rate']
        tenure = serializer.validated_data['tenure']

        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found."}, status=status.HTTP_404_NOT_FOUND)

        credit_score = calculate_credit_score(customer_id, customer.monthly_income, customer.approved_limit)
        min_interest = get_interest_rate_slab(credit_score)
        corrected_interest_rate = max(interest_rate, min_interest) if min_interest != float('inf') else interest_rate

        sum_emis = customer.get_sum_current_emis()
        proposed_emi = calculate_monthly_emi(loan_amount, corrected_interest_rate, tenure)
        loan_approved = False
        message = None
        loan_id = None

        if sum_emis + proposed_emi > customer.monthly_income * Decimal('0.5'):
            message = "Sum of EMIs exceeds 50% of monthly income."
        elif credit_score <= 10 or min_interest == float('inf'):
            message = "Credit score too low."
        else:
            loan_approved = True
            loan = Loan.objects.create(
                customer=customer,
                loan_amount=Decimal(str(loan_amount)),
                interest_rate=Decimal(str(corrected_interest_rate)),
                tenure=tenure,
                monthly_installment=proposed_emi,
                loan_approved=True
            )
            loan_id = loan.id
            # Optionally create EMI objects here (e.g., schedule monthly payments)

        response_data = {
            'loan_id': loan_id,
            'customer_id': customer_id,
            'loan_approved': loan_approved,
            'message': message,
            'monthly_installment': float(proposed_emi) if loan_approved else None,
        }
        return Response(response_data, status=status.HTTP_201_CREATED if loan_approved else status.HTTP_400_BAD_REQUEST)

class ViewLoanView(APIView):
    def get(self, request, loan_id):
        try:
            loan = Loan.objects.get(id=loan_id)
        except Loan.DoesNotExist:
            return Response({"error": "Loan not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = LoanDetailSerializer(loan)
        return Response(serializer.data, status=status.HTTP_200_OK)

class ViewLoansView(APIView):
    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found."}, status=status.HTTP_404_NOT_FOUND)
        # Filter using DB fields only; avoid non-db property filters
        active_loans = customer.loans.filter(loan_approved=True)
        serializer = CustomerLoansSerializer(active_loans, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)