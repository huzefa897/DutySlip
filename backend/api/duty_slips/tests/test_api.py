from api.common.testing import Base
from api.models import Car, DutySlip


class DutySlipValidationTests(Base):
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
