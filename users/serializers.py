from rest_framework import serializers
from .models import Customer

class CustomerSerializer(serializers.ModelSerializer):
    name = serializers.CharField(read_only=True)  # Computed property for full name

    class Meta:
        model = Customer
        fields = ['id', 'first_name', 'last_name', 'name', 'age', 'monthly_income', 'approved_limit', 'phone_number']
        read_only_fields = ['id', 'approved_limit', 'name']
        extra_kwargs = {
            'first_name': {'write_only': True}, 
            'last_name': {'write_only': True},
        }