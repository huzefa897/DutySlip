"""Shared fixtures for the API tests."""

from rest_framework.test import APITestCase

from api.models import Car, Company, DutySlip, Guest

PNG_LOGO = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAA"
    "DUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


class Base(APITestCase):
    def setUp(self):
        self.company = Company.objects.create(name="A", abn="1")
        self.other = Company.objects.create(name="B", abn="2")
        self.car = Car.objects.create(
            name="Car",
            base_rate=100,
            extra_km_rate=2,
            extra_hr_rate=3,
            outstation_rate=5,
        )
        self.guest = Guest.objects.create(company=self.company, name="Guest")

    def payload(self, **extra):
        return {
            "company": self.company.id,
            "guest": self.guest.id,
            "guest_name": "Guest",
            "date": "2025-06-01",
            "car": self.car.id,
            "start_kms": 0,
            "end_kms": 100,
            "start_time": "09:00",
            "end_time": "17:00",
            **extra,
        }

    def make_duty_slip(self, **extra):
        res = self.client.post("/api/duty-slips/", self.payload(**extra), format="json")
        self.assertEqual(res.status_code, 201, res.data)
        return DutySlip.objects.get(pk=res.data["id"])
