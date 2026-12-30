from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import TransactionModel
from .serializers import TransactionSerializer
from contract.access import contracts_for, is_write

# Contract totals are calculated from these rows (ContractModel.rent_paid), so
# creating, editing and deleting a transaction needs no extra bookkeeping.

class TransactionListCreate(generics.ListCreateAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TransactionModel.objects.filter(
            contract__in=contracts_for(self.request.user),
            contract_id=self.kwargs['contract_id'],
        ).order_by('-date')

    def perform_create(self, serializer):
        contract = get_object_or_404(
            contracts_for(self.request.user, write=True),
            pk=self.kwargs['contract_id'],
        )
        serializer.save(contract=contract, sender_id=self.request.user)

class TransactionRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TransactionModel.objects.filter(
            contract__in=contracts_for(self.request.user, write=is_write(self.request)))
