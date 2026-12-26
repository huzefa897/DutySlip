from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from api.models import (
    BusinessSettings,
    Car,
    Company,
    CompanyRate,
    DutySlip,
    Invoice,
    Guest,
)
from api.billing.calculators import compute_duty_slip


class SeedDemoTests(TestCase):
    MODELS = (
        BusinessSettings,
        Company,
        Guest,
        Car,
        CompanyRate,
        Invoice,
        DutySlip,
    )

    def seed(self):
        call_command("seed_demo", stdout=StringIO())

    def snapshot(self):
        return {m: list(m.objects.order_by("pk").values()) for m in self.MODELS}

    def test_loads_priced_duty_slips_and_invoices(self):
        self.seed()
        for model in self.MODELS:
            self.assertTrue(model.objects.exists(), model)
        for duty_type in ("regular", "outstation"):
            duty_slips = DutySlip.objects.filter(duty_type=duty_type)
            self.assertTrue(duty_slips.filter(invoice__isnull=False).exists())
            self.assertTrue(duty_slips.filter(invoice__isnull=True).exists())

        # Company override (275 base, 1.75/km) plus 35 extra km, 2.5h and parking
        duty_slip = DutySlip.objects.get(notes__contains="[demo:R02]")
        self.assertEqual(duty_slip.amount, Decimal("401.25"))
        for duty_slip in DutySlip.objects.all():
            stored = duty_slip.amount
            self.assertEqual(compute_duty_slip(duty_slip).amount, stored)
            self.assertEqual(duty_slip.company, duty_slip.guest.company)
        for invoice in Invoice.objects.all():
            duty_slips = invoice.duty_slips.all()
            self.assertEqual(invoice.total, sum(t.amount for t in duty_slips))
            self.assertEqual({t.duty_type for t in duty_slips}, {invoice.duty_type})
            self.assertEqual({t.company for t in duty_slips}, {invoice.company})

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
        self.assertTrue(company.duty_slips.exists())

    def test_a_deleted_duty_slip_comes_back_without_touching_its_invoice(self):
        self.seed()
        duty_slip = DutySlip.objects.get(notes__contains="[demo:R01]")
        invoice = duty_slip.invoice
        duty_slip.delete()
        invoices = list(Invoice.objects.values())
        self.seed()
        self.assertEqual(list(Invoice.objects.values()), invoices)
        restored = DutySlip.objects.get(notes__contains="[demo:R01]")
        self.assertIsNone(restored.invoice)
        self.assertNotIn(restored, invoice.duty_slips.all())
