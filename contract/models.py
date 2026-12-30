from calendar import monthrange
from datetime import datetime, timedelta
from decimal import Decimal
from django.db import models
from django.db.models import Sum
from django.utils import timezone
import uuid
from core.models import AppUserModel
from property.models import ApartmentModel, PropertyModel

def _as_date(value):
    if isinstance(value, datetime):
        if timezone.is_aware(value):
            value = timezone.localtime(value)
        return value.date()
    return value

class ContractModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Legacy column, no longer used: see rent_paid().
    current_rent_payed = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=50, default='active')
    #terms_and_conditions = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    #property = models.ForeignKey(PropertyModel, on_delete=models.CASCADE, null=True)
    apartment = models.ForeignKey(ApartmentModel, on_delete=models.CASCADE, null=True)
    landlord = models.ManyToManyField(AppUserModel, related_name='tenant_contracts', default=[])
    tenant = models.ManyToManyField(AppUserModel, related_name='landlord_contracts', default=[])

    def calculate_duration(self, today=None):
        """Number of completed rental months, never counting past end_date."""
        today = today or timezone.localdate()
        start = _as_date(self.start_date)
        if self.end_date:
            # end_date is the last day of the lease, so it counts as a full day.
            today = min(today, _as_date(self.end_date) + timedelta(days=1))

        months = (today.year - start.year) * 12 + today.month - start.month
        last_day_of_month = monthrange(today.year, today.month)[1]
        if today.day < start.day and today.day != last_day_of_month:
            months -= 1
        return max(months, 0)

    def current_rent_due(self, today=None):
        return self.calculate_duration(today) * self.rent

    def rent_paid(self):
        total = self.transactionmodel_set.filter(type='rent').aggregate(
            total=Sum('amount'))['total']
        return total or Decimal('0')

    def current_balance(self, today=None):
        return self.rent_paid() - self.current_rent_due(today)

class PayedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    contract = models.ForeignKey(ContractModel, on_delete=models.CASCADE)
    current_payed_rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)

class Tenant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.TextField()
    given_names = models.TextField(null=False)
    #national_register = models.TextField(null=False)
    email = models.EmailField(unique=True, null=False)
    phone_number = models.CharField(max_length=20)
    address = models.TextField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)