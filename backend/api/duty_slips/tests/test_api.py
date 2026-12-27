from django.db import connection
from django.test.utils import CaptureQueriesContext

from api.common.testing import Base
from api.models import Car, DutySlip, Invoice


class DutySlipValidationTests(Base):
    def test_listing_does_not_look_up_each_slips_invoice(self):
        invoice = Invoice.objects.create(company=self.company, guest=self.guest)
        for _ in range(3):
            self.make_duty_slip(invoice=invoice.id)

        with CaptureQueriesContext(connection) as queries:
            self.client.get("/api/duty-slips/")

        lookups = [q for q in queries if 'FROM "api_invoice"' in q["sql"]]
        self.assertEqual(lookups, [])

    def test_regular_duty_slip_needs_times(self):
        res = self.client.post(
            "/api/duty-slips/",
            self.payload(start_time=None, end_time=None),
            format="json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertFalse(DutySlip.objects.exists())

    def test_end_kms_below_start_is_rejected(self):
        res = self.client.post(
            "/api/duty-slips/", self.payload(start_kms=10, end_kms=5), format="json"
        )
        self.assertEqual(res.status_code, 400)

    def test_editing_keeps_original_rates_until_the_car_changes(self):
        duty_slip = self.make_duty_slip()
        total = duty_slip.amount
        Car.objects.filter(pk=self.car.pk).update(base_rate=500)
        url = f"/api/duty-slips/{duty_slip.id}/"

        self.client.put(url, self.payload(notes="edited"), format="json")
        duty_slip.refresh_from_db()
        self.assertEqual(duty_slip.amount, total)

        new_car = Car.objects.create(
            name="New", base_rate=900, extra_km_rate=2, extra_hr_rate=3
        )
        self.client.put(url, self.payload(car=new_car.id), format="json")
        duty_slip.refresh_from_db()
        self.assertEqual(duty_slip.base_rate, 900)
