from datetime import date, datetime, timezone as tz
from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APITestCase

from core.models import AppUserModel
from property.models import ApartmentModel, PropertyModel

from .models import ContractModel


def dt(*args):
    return datetime(*args, tzinfo=tz.utc)


class DurationTests(TestCase):
    def months(self, start, end, today):
        return ContractModel(start_date=start, end_date=end).calculate_duration(today)

    def test_counts_completed_months_only(self):
        self.assertEqual(self.months(dt(2026, 1, 31), None, date(2026, 2, 1)), 0)
        self.assertEqual(self.months(dt(2026, 1, 31), None, date(2026, 2, 28)), 1)
        self.assertEqual(self.months(dt(2026, 1, 15), None, date(2026, 3, 14)), 1)
        self.assertEqual(self.months(dt(2026, 1, 15), None, date(2026, 3, 15)), 2)

    def test_stops_at_end_date(self):
        self.assertEqual(self.months(dt(2026, 1, 1), dt(2026, 6, 30), date(2026, 12, 28)), 6)

    def test_future_start(self):
        self.assertEqual(self.months(dt(2027, 1, 1), None, date(2026, 12, 28)), 0)


class AccessTests(APITestCase):
    def setUp(self):
        make = AppUserModel.objects.create_user
        self.owner = make("owner", "owner@example.com", "pw")
        self.tenant = make("tenant", "tenant@example.com", "pw")
        self.stranger = make("stranger", "stranger@example.com", "pw")
        self.property = PropertyModel.objects.create(type="house")
        self.property.landlord.add(self.owner)
        self.apartment = ApartmentModel.objects.create(type="flat", property=self.property)
        self.contract = ContractModel.objects.create(
            apartment=self.apartment, start_date=dt(2026, 1, 1),
            end_date=dt(2026, 6, 30), rent=1000)
        self.contract.tenant.add(self.tenant)
        self.urls = [
            f"/api/property/properties/{self.property.pk}/",
            f"/api/property/apartments/{self.apartment.pk}/",
            f"/api/contract/contracts/{self.contract.pk}/",
        ]
        self.contracts_url = f"/api/contract/apartments/{self.apartment.pk}/contracts/"
        self.body = {"start_date": "2027-01-01T00:00Z",
                     "end_date": "2027-12-31T00:00Z", "rent": "900",
                     "tenant": [self.tenant.pk]}

    def test_stranger_sees_and_changes_nothing(self):
        self.client.force_authenticate(self.stranger)
        for url in self.urls + [self.urls[-1] + "balance/"]:
            self.assertEqual(self.client.get(url).status_code, 404, url)
        for url in self.urls:
            self.assertEqual(self.client.patch(url, {}).status_code, 404, url)
            self.assertEqual(self.client.delete(url).status_code, 404, url)
        self.assertEqual(self.client.get("/api/property/properties/").data, [])
        self.assertEqual(self.client.get(self.contracts_url).data, [])
        response = self.client.post(self.contracts_url, self.body)
        self.assertEqual(response.status_code, 404)
        response = self.client.post(
            f"/api/property/properties/{self.property.pk}/apartments/", {"type": "x"})
        self.assertEqual(response.status_code, 404)

    def test_tenant_reads_contract_but_cannot_change_it(self):
        self.client.force_authenticate(self.tenant)
        self.assertEqual(self.client.get(self.urls[-1]).status_code, 200)
        self.assertEqual(self.client.patch(self.urls[-1], {"rent": "1"}).status_code, 404)
        self.assertEqual(self.client.delete(self.urls[-1]).status_code, 404)
        self.assertEqual(self.client.post(self.contracts_url, self.body).status_code, 404)

    def test_owner_creates_contract_for_apartment_in_url(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post(self.contracts_url, self.body)
        self.assertEqual(response.status_code, 201, response.data)
        contract = ContractModel.objects.get(pk=response.data["id"])
        self.assertEqual(contract.apartment, self.apartment)
        self.assertEqual(list(contract.landlord.all()), [self.owner])

    def test_paid_amount_cannot_be_set_by_client(self):
        self.client.force_authenticate(self.owner)
        response = self.client.patch(self.urls[-1], {"current_rent_payed": "999999"})
        self.assertEqual(response.data["current_rent_payed"], "0.00")
        self.assertEqual(self.contract.current_balance(date(2026, 12, 28)), Decimal("-6000"))

    def test_owner_creates_property(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post("/api/property/properties/", {"type": "house"})
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["landlord"], [self.owner.pk])
