from importlib import import_module

from django.apps import apps

from api.common.testing import Base
from api.models import Car, CompanyCarRate, DutySlip


class CompanyRatePricingTests(Base):
    def test_outstation_override_is_saved_and_used(self):
        self.client.post(
            f"/api/companies/{self.company.id}/rates/",
            {"car": self.car.id, "outstation_rate": 9},
            format="json",
        )
        self.assertEqual(CompanyCarRate.objects.get().outstation_rate, 9)
        self.assertEqual(self.make_trip(trip_type="outstation").row_total, 900)

    def test_recovered_hourly_rate_reprices_to_the_same_total(self):
        trip = self.make_trip(end_time="18:20")  # 1h20m of overtime
        total = trip.row_total
        DutySlip.objects.update(extra_hr_rate=None)
        import_module("api.migrations.0013_dutyslip_rates").recover_rates(apps, None)
        trip.refresh_from_db()
        self.assertEqual(trip.extra_hr_rate, 3)
        self.client.put(
            f"/api/trips/{trip.id}/",
            self.payload(end_time="18:20", notes="edited"),
            format="json",
        )
        trip.refresh_from_db()
        self.assertEqual(trip.row_total, total)

    def test_recovered_base_rate_reprices_to_the_same_total(self):
        # Each extra charge was rounded on its own, so they don't add back up
        Car.objects.filter(pk=self.car.pk).update(
            base_rate=100, extra_km_rate="2.04", extra_hr_rate="3.31"
        )
        changes = {"end_kms": "81.11", "end_time": "18:20"}
        trip = self.make_trip(**changes)
        trip.refresh_from_db()
        total = trip.row_total
        DutySlip.objects.update(base_rate=None, extra_km_rate=None, extra_hr_rate=None)
        import_module("api.migrations.0013_dutyslip_rates").recover_rates(apps, None)
        trip.refresh_from_db()
        self.assertEqual(trip.base_rate, 100)
        self.client.put(
            f"/api/trips/{trip.id}/",
            self.payload(notes="edited", **changes),
            format="json",
        )
        trip.refresh_from_db()
        self.assertEqual(trip.row_total, total)
