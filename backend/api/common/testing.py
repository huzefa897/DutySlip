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
    """Run second while first has made its changes but not yet committed them.

    Returns what second returned. A failure in either one is raised here, so a
    change that never ran can't look like one that was refused.
    """
    done, finish = threading.Event(), threading.Event()
    result, errors = {}, []

    def run(change):
        try:
            change()
        except Exception as error:
            errors.append(error)
        finally:
            connection.close()

    def one():
        with transaction.atomic():
            first()
            done.set()
            finish.wait(5)

    def two():
        result["second"] = second()

    threads = [threading.Thread(target=run, args=(change,)) for change in (one, two)]
    threads[0].start()
    for _ in range(100):
        if done.wait(0.05) or not threads[0].is_alive():
            break
    if not done.is_set() and not errors:
        finish.set()
        raise RuntimeError("The first change did not finish.")
    if done.is_set():
        threads[1].start()
        threads[1].join(1)  # if it has to wait its turn, it is still running here
    finish.set()
    for thread in threads:
        if thread.ident:
            thread.join(5)
            if thread.is_alive():
                raise RuntimeError("A change did not finish; it may be deadlocked.")
    if errors:
        raise errors[0]
    return result["second"]
