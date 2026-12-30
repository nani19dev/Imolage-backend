from django.core.management.base import BaseCommand

from contract.models import ContractModel
from property.models import PropertyModel


class Command(BaseCommand):
    help = "Read-only report of records affected by the ownership and balance changes."

    def handle(self, *args, **options):
        for prop in PropertyModel.objects.filter(landlord__isnull=True):
            self.stdout.write(f"Property without landlord (hidden in the API): {prop.pk} {prop.name}")
        for contract in ContractModel.objects.all():
            if contract.apartment_id is None:
                self.stdout.write(f"Contract without apartment: {contract.pk}")
            paid = contract.rent_paid()
            if contract.current_rent_payed != paid:
                self.stdout.write(
                    f"Contract {contract.pk}: stored paid {contract.current_rent_payed}, "
                    f"rent transactions {paid}")
        self.stdout.write("Check finished.")