"""Who may see or change which records.

Ownership comes from PropertyModel.landlord. A property's landlords can read and
write everything under it; a contract's tenants can only read.
"""
from django.db.models import Q
from rest_framework.permissions import SAFE_METHODS

from .models import ContractModel


def contracts_for(user, write=False):
    allowed = Q(apartment__property__landlord=user)
    if not write:
        allowed |= Q(tenant=user)
    return ContractModel.objects.filter(allowed).distinct()


def is_write(request):
    return request.method not in SAFE_METHODS
