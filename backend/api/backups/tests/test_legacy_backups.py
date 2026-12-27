"""Backups already on people's disks must keep restoring after any rename.

backup_v1.json is frozen: it is what version 1.0 wrote. Never update it to match
new names.
"""

import json
from decimal import Decimal
from pathlib import Path

from rest_framework.test import APITestCase

from api.models import Company, CompanyRate, DutySlip, Guest, Invoice

FIXTURE = Path(__file__).with_name("backup_v1.json")


class VersionOneBackupTests(APITestCase):
    def setUp(self):
        self.backup = json.loads(FIXTURE.read_text())

    def restore(self):
        res = self.client.post("/api/restore/", self.backup, format="json")
        self.assertEqual(res.status_code, 200, res.data)

    def check_records(self):
        slip = DutySlip.objects.get(pk=29)
        invoice = Invoice.objects.get(pk=23)
        self.assertEqual(slip.invoice, invoice)
        self.assertEqual(slip.guest.name, "Ann")
        self.assertEqual(slip.guest_name, "Ann")
        self.assertEqual(slip.duty_type, "regular")
        self.assertEqual(slip.amount, Decimal("130"))
        self.assertEqual(invoice.guest.name, "Ann")
        self.assertEqual(invoice.duty_type, "regular")
        self.assertEqual(invoice.total, Decimal("130"))
        self.assertEqual(invoice.status, "finalised")
        self.assertEqual(invoice.created_at.year, 2024)

    def test_restores_every_record_and_value(self):
        self.restore()

        self.check_records()
        self.assertEqual(Guest.objects.get().pk, 17)
        self.assertEqual(CompanyRate.objects.get().base_rate, Decimal("90"))
        # New records must not collide with restored IDs
        Company.objects.create(name="C", abn="3")

    def test_restores_a_backup_made_before_parties_and_stored_rates(self):
        del self.backup["parties"]
        for field in ("base_rate", "extra_km_rate", "extra_hr_rate"):
            del self.backup["trips"][0][field]

        self.restore()

        self.check_records()
        slip = DutySlip.objects.get()
        self.assertEqual(slip.base_rate, Decimal("100"))
        self.assertEqual(slip.extra_km_rate, Decimal("2"))
        self.assertEqual(slip.extra_hr_rate, Decimal("3"))

    def test_a_blank_name_on_a_duty_slip_still_finds_its_guest(self):
        del self.backup["parties"]
        self.backup["trips"][0]["party_name"] = ""

        self.restore()

        self.assertEqual(DutySlip.objects.get().guest.name, "Ann")

    def test_a_recovered_hourly_rate_reprices_to_the_same_total(self):
        trip = self.backup["trips"][0]
        # 1h20m of overtime, so the stored hours are rounded
        trip.update(
            end_time="18:20:00",
            extra_hrs="1.33",
            extra_hrs_amount="4.00",
            row_total="131.00",
        )
        for field in ("base_rate", "extra_km_rate", "extra_hr_rate"):
            del trip[field]
        self.restore()

        slip = DutySlip.objects.get()
        self.assertEqual(slip.extra_hr_rate, Decimal("3"))
        total = slip.amount
        data = self.client.get(f"/api/duty-slips/{slip.id}/").data
        self.client.put(f"/api/duty-slips/{slip.id}/", data, format="json")
        slip.refresh_from_db()
        self.assertEqual(slip.amount, total)

    def test_a_recovered_base_rate_reprices_to_the_same_total(self):
        # Each extra charge was rounded on its own, so they don't add back up
        trip = self.backup["trips"][0]
        trip.update(
            end_kms="81.11",
            total_kms="81.11",
            extra_kms="1.11",
            extra_kms_amount="2.26",
            end_time="18:20:00",
            extra_hrs="1.33",
            extra_hrs_amount="4.41",
            row_total="113.68",
        )
        for field in ("base_rate", "extra_km_rate", "extra_hr_rate"):
            del trip[field]
        self.restore()

        slip = DutySlip.objects.get()
        self.assertEqual(slip.base_rate, Decimal("100"))
        data = self.client.get(f"/api/duty-slips/{slip.id}/").data
        self.client.put(f"/api/duty-slips/{slip.id}/", data, format="json")
        slip.refresh_from_db()
        self.assertEqual(slip.amount, Decimal("113.68"))
