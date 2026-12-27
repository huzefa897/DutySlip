from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from api.models import (
    BusinessSettings,
    Car,
    Company,
    CompanyCarRate,
    DutySlip,
    Invoice,
    Party,
)
from api.billing.calculators import compute_trip


class SeedDemoTests(TestCase):
    MODELS = (
        BusinessSettings,
        Company,
        Party,
        Car,
        CompanyCarRate,
        Invoice,
        DutySlip,
    )

    def seed(self):
        call_command("seed_demo", stdout=StringIO())

    def snapshot(self):
        return {m: list(m.objects.order_by("pk").values()) for m in self.MODELS}

    def test_loads_priced_trips_and_invoices(self):
        self.seed()
        for model in self.MODELS:
            self.assertTrue(model.objects.exists(), model)
        for trip_type in ("regular", "outstation"):
            trips = DutySlip.objects.filter(trip_type=trip_type)
            self.assertTrue(trips.filter(invoice__isnull=False).exists())
            self.assertTrue(trips.filter(invoice__isnull=True).exists())

        # Company override (275 base, 1.75/km) plus 35 extra km, 2.5h and parking
        trip = DutySlip.objects.get(notes__contains="[demo:R02]")
        self.assertEqual(trip.row_total, Decimal("401.25"))
        for trip in DutySlip.objects.all():
            stored = trip.row_total
            self.assertEqual(compute_trip(trip).row_total, stored)
            self.assertEqual(trip.company, trip.party.company)
        for invoice in Invoice.objects.all():
            trips = invoice.trips.all()
            self.assertEqual(invoice.grand_total, sum(t.row_total for t in trips))
            self.assertEqual({t.trip_type for t in trips}, {invoice.invoice_type})
            self.assertEqual({t.company for t in trips}, {invoice.company})

    def test_running_again_changes_nothing(self):
        self.seed()
        before = self.snapshot()
        self.seed()
        self.assertEqual(self.snapshot(), before)

    def test_existing_data_is_left_alone(self):
        BusinessSettings.objects.create(
            name="Mine", abn="9", address="x", phone="1", email="a@b.co"
        )
        company = Company.objects.create(name="Renamed by user", abn="DEMO-001")
        Car.objects.create(
            name="Demo Van", base_rate=1, extra_km_rate=1, extra_hr_rate=1
        )
        before = self.snapshot()
        self.seed()
        after = self.snapshot()
        for model, rows in before.items():
            for row in rows:
                self.assertIn(row, after[model])
        self.assertEqual(BusinessSettings.objects.count(), 1)
        self.assertEqual(Car.objects.filter(name="Demo Van").count(), 1)
        self.assertTrue(company.trips.exists())

    def test_a_deleted_trip_comes_back_without_touching_its_invoice(self):
        self.seed()
        trip = DutySlip.objects.get(notes__contains="[demo:R01]")
        invoice = trip.invoice
        trip.delete()
        invoices = list(Invoice.objects.values())
        self.seed()
        self.assertEqual(list(Invoice.objects.values()), invoices)
        restored = DutySlip.objects.get(notes__contains="[demo:R01]")
        self.assertIsNone(restored.invoice)
        self.assertNotIn(restored, invoice.trips.all())
