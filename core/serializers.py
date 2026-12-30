from rest_framework import serializers
from .models import *
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

class AppUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppUserModel
        fields = ['username', 'email', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def validate(self, attrs):
        user = AppUserModel(username=attrs.get('username'), email=attrs.get('email'))
        try:
            validate_password(attrs['password'], user)
        except ValidationError as error:
            raise serializers.ValidationError({'password': list(error.messages)})
        return attrs
    
    # hash the password
    def create(self, validated_data):
        user = AppUserModel.objects.create_user(**validated_data)
        return user
    