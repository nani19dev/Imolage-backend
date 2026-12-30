from rest_framework import serializers
from .models import *

class ContractSerializer(serializers.ModelSerializer):
    # Calculated from the rent transactions, so it cannot be set by a client.
    current_rent_payed = serializers.SerializerMethodField()

    class Meta:
        model = ContractModel
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True},
            'apartment': {'read_only': True},
            'landlord': {'read_only': True},
        }

    def get_current_rent_payed(self, contract):
        return f"{contract.rent_paid():.2f}"

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError(
                {'end_date': 'The end date cannot be before the start date.'})
        return attrs

class PayedSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayedModel
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True}
        }

class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True}
        }