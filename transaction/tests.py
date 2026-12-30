from datetime import datetime, timezone as tz
from decimal import Decimal

from rest_framework.test import APITestCase

from contract.models import ContractModel
from core.models import AppUserModel
from property.models import ApartmentModel, PropertyModel

from .models import TransactionModel


class TransactionTests(APITestCase):
    def setUp(self):
        make = AppUserModel.objects.create_user
        self.owner = make("owner", "owner@example.com", "pw")
        self.tenant = make("tenant", "tenant@example.com", "pw")
        self.stranger = make("stranger", "stranger@example.com", "pw")
        prop = PropertyModel.objects.create(type="house")
        prop.landlord.add(self.owner)
        apartment = ApartmentModel.objects.create(type="flat", property=prop)
        start = datetime(2026, 1, 1, tzinfo=tz.utc)
        self.contract = ContractModel.objects.create(
            apartment=apartment, start_date=start,
            end_date=datetime(2026, 6, 30, tzinfo=tz.utc), rent=1000)
        self.contract.tenant.add(self.tenant)
        self.url = f"/api/transaction/contracts/{self.contract.pk}/transactions/"
        self.body = {"type": "rent", "amount": "500.00", "payment_method": "cash",
                     "date": "2026-02-01T00:00Z"}
        self.client.force_authenticate(self.owner)

    def create(self, **changes):
        response = self.client.post(self.url, {**self.body, **changes})
        self.assertEqual(response.status_code, 201, response.data)
        return f"/api/transaction/transactions/{response.data['id']}/"

    def assertPaid(self, amount):
        self.assertEqual(self.contract.rent_paid(), Decimal(amount))

    def test_patch_keeps_the_payment(self):
        url = self.create()
        self.assertEqual(self.client.patch(url, {"description": "typo"}).status_code, 200)
        self.assertEqual(TransactionModel.objects.count(), 1)
        self.assertPaid("500")

    def test_invalid_update_changes_nothing(self):
        url = self.create()
        self.assertEqual(self.client.put(url, {"amount": "abc"}).status_code, 400)
        self.assertPaid("500")

    def test_put_does_not_duplicate(self):
        url = self.create(type="maintenance")
        response = self.client.put(url, {**self.body, "type": "maintenance"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(TransactionModel.objects.count(), 1)
        self.assertPaid("0")

    def test_delete_removes_any_type(self):
        for kind in ("rent", "maintenance"):
            url = self.create(type=kind)
            self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(TransactionModel.objects.count(), 0)
        self.assertPaid("0")

    def test_access(self):
        url = self.create()
        self.client.force_authenticate(self.tenant)
        self.assertEqual(len(self.client.get(self.url).data), 1)
        self.assertEqual(self.client.post(self.url, self.body).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.client.force_authenticate(self.stranger)
        self.assertEqual(self.client.get(self.url).data, [])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(self.url, self.body).status_code, 404)
        self.assertPaid("500")
