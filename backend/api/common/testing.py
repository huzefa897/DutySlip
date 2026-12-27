"""Shared fixtures for the API tests."""

import threading

from django.db import connection, transaction
from rest_framework.test import APITestCase

from api.models import Car, Company, DutySlip, Guest

PNG_LOGO = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAA"
    "DUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


class Fixtures:
    def setUp(self):
        super().setUp()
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


class Base(Fixtures, APITestCase):
    pass


def overlap(first, second):
    """Run second while first has made its changes but not yet committed them."""
    done, finish = threading.Event(), threading.Event()
    result = {}

    def one():
        try:
            with transaction.atomic():
                first()
                done.set()
                finish.wait(5)
        finally:
            connection.close()

    def two():
        try:
            result["second"] = second()
        finally:
            connection.close()

    threads = [threading.Thread(target=one), threading.Thread(target=two)]
    threads[0].start()
    assert done.wait(5), "the first change did not finish"
    threads[1].start()
    threads[1].join(1)  # if it has to wait its turn, it is still running here
    finish.set()
    for thread in threads:
        thread.join(5)
    return result.get("second")
