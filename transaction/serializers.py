from rest_framework import serializers
from .models import *

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionModel
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True},
            'contract': {'read_only': True},
            'sender_id': {'read_only': True},
        }