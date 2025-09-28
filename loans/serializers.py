from rest_framework import serializers
from .models import Loan
from users.models import Customer
from .utils import calculate_monthly_emi

class LoanEligibilitySerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.FloatField(min_value=0)
    interest_rate = serializers.FloatField(min_value=0)
    tenure = serializers.IntegerField(min_value=1)

    def validate_customer_id(self, value):
        if not Customer.objects.filter(id=value).exists():
            raise serializers.ValidationError("Customer does not exist.")
        return value

class LoanCreateSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.FloatField(min_value=0)
    interest_rate = serializers.FloatField(min_value=0)
    tenure = serializers.IntegerField(min_value=1)

    def validate_customer_id(self, value):
        if not Customer.objects.filter(id=value).exists():
            raise serializers.ValidationError("Customer does not exist.")
        return value

class LoanDetailSerializer(serializers.ModelSerializer):
    customer = serializers.SerializerMethodField()
    loan_id = serializers.IntegerField(source='id', read_only=True)

    class Meta:
        model = Loan
        fields = ['loan_id', 'customer', 'loan_amount', 'interest_rate', 'loan_approved', 'monthly_installment', 'tenure']
        read_only_fields = ['loan_id', 'loan_approved', 'monthly_installment']

    def get_customer(self, obj):
        customer = obj.customer
        return {
            'id': customer.id,
            'first_name': customer.first_name,
            'last_name': customer.last_name,
            'phone_number': customer.phone_number,
            'age': customer.age,
        }

class CustomerLoansSerializer(serializers.ModelSerializer):
    loan_id = serializers.IntegerField(source='id')
    repayments_left = serializers.IntegerField(read_only=True)

    class Meta:
        model = Loan
        fields = ['loan_id', 'loan_amount', 'interest_rate', 'monthly_installment', 'repayments_left']
        read_only_fields = ['loan_id', 'monthly_installment', 'repayments_left']