from rest_framework import serializers
from .models import *

class PropertySerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyModel
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True},
            'landlord': {'read_only': True}
        }

class ApartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApartmentModel
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True},
            'property': {'read_only': True}
        }

class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomModel
        fields = '__all__'
        extra_kwargs = {
            'id': {'read_only': True}
        }

    def validate_apartment(self, apartment):
        user = self.context['request'].user
        if not apartment.property.landlord.filter(pk=user.pk).exists():
            raise serializers.ValidationError('Apartment not found.')
        return apartment