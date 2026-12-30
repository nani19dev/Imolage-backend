from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import ApartmentModel, PropertyModel, RoomModel
from .serializers import ApartmentSerializer, PropertySerializer, RoomSerializer

#Property
class OwnedPropertiesMixin:
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return PropertyModel.objects.filter(landlord=self.request.user)

#Property
class PropertyListCreate(OwnedPropertiesMixin, generics.ListCreateAPIView):
    serializer_class = PropertySerializer

    @transaction.atomic
    def perform_create(self, serializer):
        serializer.save().landlord.add(self.request.user)

class PropertyRetrieveUpdateDestroy(OwnedPropertiesMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = PropertySerializer

#Apartment
class ApartmentListCreate(generics.ListCreateAPIView):
    serializer_class = ApartmentSerializer
    permission_classes = [IsAuthenticated]

    def get_property(self):
        return get_object_or_404(
            PropertyModel, pk=self.kwargs['property_id'], landlord=self.request.user)

    def get_queryset(self):
        return ApartmentModel.objects.filter(property=self.get_property())

    def perform_create(self, serializer):
        serializer.save(property=self.get_property())

class OwnedApartmentsMixin:
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ApartmentModel.objects.filter(property__landlord=self.request.user)

class ApartmentRetrieveUpdateDestroy(OwnedApartmentsMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ApartmentSerializer

#Room
class OwnedRoomsMixin:
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return RoomModel.objects.filter(apartment__property__landlord=self.request.user)

class RoomListCreate(OwnedRoomsMixin, generics.ListCreateAPIView):
    serializer_class = RoomSerializer

class RoomRetrieveUpdateDestroy(OwnedRoomsMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RoomSerializer
