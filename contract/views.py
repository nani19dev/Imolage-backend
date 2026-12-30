from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import PayedModel, Tenant
from .serializers import ContractSerializer, PayedSerializer, TenantSerializer
from .access import contracts_for, is_write

from django.db import transaction
from property.models import ApartmentModel

#Contract
class ContractListCreate(generics.ListCreateAPIView):
    serializer_class = ContractSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return contracts_for(self.request.user).filter(
            apartment_id=self.kwargs['apartment_id'])

    @transaction.atomic
    def perform_create(self, serializer):
        apartment = get_object_or_404(
            ApartmentModel,
            pk=self.kwargs['apartment_id'],
            property__landlord=self.request.user,
        )
        contract = serializer.save(apartment=apartment)
        contract.landlord.set(apartment.property.landlord.all())

class ContractRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ContractSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return contracts_for(self.request.user, write=is_write(self.request))

class ContractBalanceRetrieve(generics.RetrieveAPIView):
    serializer_class = ContractSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return contracts_for(self.request.user)

    def retrieve(self, request, *args, **kwargs):
        return Response({'balance': self.get_object().current_balance()})

#Payed
class PayedRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = PayedModel.objects.all()
    serializer_class = PayedSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "contract_id"

#Tenant
class TenantListCreate(generics.ListCreateAPIView):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    permission_classes = [IsAuthenticated]

class TenantRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "pk"