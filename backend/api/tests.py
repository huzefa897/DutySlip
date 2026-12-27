import base64
import threading
from datetime import datetime, timezone
from decimal import Decimal
from importlib import import_module
from io import StringIO
from unittest import mock

from django.apps import apps
from django.core.management import call_command
from django.db import connection, transaction
from django.test import SimpleTestCase, TestCase, TransactionTestCase
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APITestCase

from .models import (
    BusinessSettings,
    Car,
    Company,
    CompanyCarRate,
    DutySlip,
    Invoice,
    Party,
)
from .services import compute_invoice_total, compute_trip
from .views import InvoiceURLFetcher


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
        self.party = Party.objects.create(company=self.company, name="Guest")

    def payload(self, **extra):
        return {
            "company": self.company.id,
            "party": self.party.id,
            "party_name": "Guest",
            "date": "2025-06-01",
            "car": self.car.id,
            "start_kms": 0,
            "end_kms": 100,
            "start_time": "09:00",
            "end_time": "17:00",
            **extra,
        }

    def make_trip(self, **extra):
        res = self.client.post("/api/trips/", self.payload(**extra), format="json")
        self.assertEqual(res.status_code, 201, res.data)
        return DutySlip.objects.get(pk=res.data["id"])


class TripTests(Base):
    def test_listing_does_not_look_up_each_slips_invoice(self):
        invoice = Invoice.objects.create(company=self.company, party=self.party)
        for _ in range(3):
            self.make_trip(invoice=invoice.id)

        with CaptureQueriesContext(connection) as queries:
            self.client.get("/api/trips/")

        lookups = [q for q in queries if 'FROM "api_invoice"' in q["sql"]]
        self.assertEqual(lookups, [])

    def test_regular_trip_needs_times(self):
        res = self.client.post(
            "/api/trips/",
            self.payload(start_time=None, end_time=None),
            format="json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertFalse(DutySlip.objects.exists())

    def test_end_kms_below_start_is_rejected(self):
        res = self.client.post(
            "/api/trips/", self.payload(start_kms=10, end_kms=5), format="json"
        )
        self.assertEqual(res.status_code, 400)

    def test_editing_keeps_original_rates_until_the_car_changes(self):
        trip = self.make_trip()
        total = trip.row_total
        Car.objects.filter(pk=self.car.pk).update(base_rate=500)
        url = f"/api/trips/{trip.id}/"

        self.client.put(url, self.payload(notes="edited"), format="json")
        trip.refresh_from_db()
        self.assertEqual(trip.row_total, total)

        new_car = Car.objects.create(
            name="New", base_rate=900, extra_km_rate=2, extra_hr_rate=3
        )
        self.client.put(url, self.payload(car=new_car.id), format="json")
        trip.refresh_from_db()
        self.assertEqual(trip.base_rate, 900)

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


class InvoiceTests(Base):
    def test_assign_rejects_other_company_and_finalised(self):
        trip = self.make_trip()
        wrong = Invoice.objects.create(company=self.other)
        closed = Invoice.objects.create(company=self.company, status="finalised")
        for invoice in (wrong, closed):
            res = self.client.post(
                f"/api/invoices/{invoice.id}/assign/",
                {"trip_ids": [trip.id]},
                format="json",
            )
            self.assertEqual(res.status_code, 400)
        res = self.client.post(
            "/api/trips/", self.payload(invoice=closed.id), format="json"
        )
        self.assertEqual(res.status_code, 400)

    def test_moving_a_trip_updates_the_old_total(self):
        trip = self.make_trip()
        first = Invoice.objects.create(company=self.company)
        second = Invoice.objects.create(company=self.company)
        for invoice in (first, second):
            self.client.post(
                f"/api/invoices/{invoice.id}/assign/",
                {"trip_ids": [trip.id]},
                format="json",
            )
        first.refresh_from_db()
        self.assertEqual(first.grand_total, 0)

    def test_reference_year_is_the_invoice_year(self):
        invoice = Invoice.objects.create(company=self.company)
        Invoice.objects.filter(pk=invoice.pk).update(
            created_at=datetime(2024, 3, 1, tzinfo=timezone.utc)
        )
        res = self.client.get(f"/api/invoices/{invoice.id}/excel/")
        self.assertIn("786/110/2024", res["Content-Disposition"])


PNG_LOGO = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAA"
    "DUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


class InvoicePdfFetcherTests(SimpleTestCase):
    def test_only_embedded_data_and_google_fonts_are_fetched(self):
        fetcher = InvoiceURLFetcher()
        with mock.patch("weasyprint.urls.URLFetcher.fetch") as fetch:
            for url in (
                PNG_LOGO,
                "https://fonts.googleapis.com/css2?family=Montserrat",
                "https://fonts.gstatic.com/s/font.woff2",
            ):
                fetcher.fetch(url)
            self.assertEqual(fetch.call_count, 3)

            for url in (
                "file:///etc/hosts",
                "ftp://internal.example/x",
                "http://internal.example/x",
                "http://fonts.googleapis.com/css",
                "https://fonts.googleapis.com.evil.example/css",
                "https://fonts.googleapis.com@evil.example/css",
            ):
                with self.assertRaises(ValueError, msg=url):
                    fetcher.fetch(url)
            self.assertEqual(fetch.call_count, 3)


class BackupTests(Base):
    def setUp(self):
        super().setUp()
        BusinessSettings.objects.create(
            name="Biz",
            abn="1",
            address="x",
            phone="1",
            email="a@b.co",
            logo=PNG_LOGO,
            github_token="secret-token",
            github_username="me",
            github_repo="backups",
        )
        self.invoice = Invoice.objects.create(
            company=self.company, party=self.party, party_name="Guest"
        )
        Invoice.objects.filter(pk=self.invoice.pk).update(
            created_at=datetime(2024, 3, 1, tzinfo=timezone.utc)
        )
        self.make_trip(invoice=self.invoice.id)

    def backup(self):
        with mock.patch("api.views.push_to_github"):
            return self.client.get("/api/backup/").json()

    def restore(self, data):
        return self.client.post("/api/restore/", data, format="json")

    def test_round_trip(self):
        data = self.backup()
        res = self.restore(data)
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(DutySlip.objects.get().party.name, "Guest")
        self.assertEqual(Invoice.objects.get().created_at.year, 2024)
        biz = BusinessSettings.objects.get()
        self.assertEqual(biz.github_token, "secret-token")
        self.assertEqual(biz.logo, PNG_LOGO)
        # New records must not collide with restored IDs
        Company.objects.create(name="C", abn="3")
        self.make_trip()

    def test_restore_brings_back_the_logo(self):
        data = self.backup()
        BusinessSettings.objects.update(logo=None)
        self.assertEqual(self.restore(data).status_code, 200)
        self.assertEqual(BusinessSettings.objects.get().logo, PNG_LOGO)

    def test_restore_ignores_a_logo_that_is_not_an_embedded_image(self):
        svg = base64.b64encode(
            b'<svg xmlns="http://www.w3.org/2000/svg">'
            b'<image href="http://internal.example/x"/></svg>'
        ).decode()
        data = self.backup()
        for logo in (
            "http://internal.example/x.png",
            "file:///etc/hosts",
            f"data:image/svg+xml;base64,{svg}",
            f"data:image/png;base64,{svg}",  # SVG labelled as PNG
            123,
        ):
            data["business_settings"][0]["logo"] = logo
            self.assertEqual(self.restore(data).status_code, 200)
            self.assertEqual(BusinessSettings.objects.get().logo, PNG_LOGO, logo)

    def test_old_backup_without_parties(self):
        data = self.backup()
        del data["parties"]
        for row in data["trips"]:
            for field in ("base_rate", "extra_km_rate", "extra_hr_rate"):
                del row[field]
        res = self.restore(data)
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(DutySlip.objects.get().party.name, "Guest")
        self.assertEqual(Invoice.objects.get().party.name, "Guest")
        self.assertEqual(DutySlip.objects.get().base_rate, 100)

    def test_old_backup_does_not_bring_back_an_old_token(self):
        data = self.backup()
        data["business_settings"][0]["github_token"] = "revoked-token"
        self.assertEqual(self.restore(data).status_code, 200)
        self.assertEqual(BusinessSettings.objects.get().github_token, "secret-token")

    def test_old_backup_with_a_blank_name_keeps_the_party(self):
        self.make_trip()
        data = self.backup()
        del data["parties"]
        data["trips"][0]["party_name"] = ""
        self.assertEqual(self.restore(data).status_code, 200)
        self.assertTrue(DutySlip.objects.filter(party__name="Guest").exists())

    def test_failed_restore_changes_nothing(self):
        data = self.backup()
        data["trips"][0]["car_id"] = 999999
        data["trips"][0]["no_such_field"] = 1
        res = self.restore(data)
        self.assertEqual(res.status_code, 400)
        self.assertEqual(DutySlip.objects.count(), 1)
        self.assertEqual(Party.objects.count(), 1)

    def test_token_is_never_returned(self):
        self.assertNotIn("secret-token", str(self.backup()))
        self.assertNotIn("github_token", self.client.get("/api/settings/").data)

    def test_github_restore_only_uses_the_configured_repo(self):
        for url in (
            "https://evil.example/x.json",
            "https://raw.githubusercontent.com/someone/else/x.json",
            "https://raw.githubusercontent.com/me/backups/../../else/x/main/b.json",
            "https://raw.githubusercontent.com/me/backups/%2e%2e/%2E%2E/else/b.json",
        ):
            with mock.patch("api.views.http_requests.get") as get:
                res = self.client.post(
                    "/api/backup/github/restore/",
                    {"download_url": url},
                    format="json",
                )
            self.assertEqual(res.status_code, 400)
            get.assert_not_called()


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


class InvoiceEditTests(Base):
    def setUp(self):
        super().setUp()
        self.invoice = Invoice.objects.create(
            company=self.company, party=self.party, invoice_type="regular"
        )
        self.mine = self.make_trip(invoice=self.invoice.id)
        self.unrelated = self.make_trip()
        self.url = f"/api/invoices/{self.invoice.id}/edit/"

    def test_adding_a_slip_to_an_invoice_updates_its_total(self):
        total = Invoice.objects.get(pk=self.invoice.pk).grand_total
        self.assertEqual(total, self.mine.row_total)

    def test_returns_only_this_invoices_duty_slips(self):
        res = self.client.get(self.url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual([t["id"] for t in res.data["duty_slips"]], [self.mine.id])
        self.assertEqual(res.data["invoice"]["id"], self.invoice.id)

    def test_update_keeps_the_slip_on_the_invoice_and_retotals_it(self):
        before = Invoice.objects.get(pk=self.invoice.pk).grand_total
        res = self.client.put(
            f"{self.url}{self.mine.id}/",
            self.payload(invoice=None, parking=25),
            format="json",
        )
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["invoice"], self.invoice.id)
        after = Invoice.objects.get(pk=self.invoice.pk).grand_total
        self.assertEqual(after - before, Decimal("25"))

    def test_slips_outside_the_invoice_cannot_be_changed(self):
        url = f"{self.url}{self.unrelated.id}/"
        put = self.client.put(url, self.payload(), format="json")
        self.assertEqual(put.status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.assertTrue(DutySlip.objects.filter(pk=self.unrelated.pk).exists())

    def test_delete_removes_the_slip_and_retotals(self):
        res = self.client.delete(f"{self.url}{self.mine.id}/")
        self.assertEqual(res.status_code, 204)
        self.assertEqual(Invoice.objects.get(pk=self.invoice.pk).grand_total, 0)

    def test_the_slip_is_locked_while_it_is_changed_or_deleted(self):
        url = f"{self.url}{self.mine.id}/"
        for send in (self.client.put, self.client.delete):
            with CaptureQueriesContext(connection) as queries:
                send(url, self.payload(), format="json")
            locks = [q for q in queries if "FOR UPDATE" in q["sql"]]
            self.assertTrue(locks, send.__name__)

    def test_more_slips_do_not_mean_more_queries(self):
        def count():
            with CaptureQueriesContext(connection) as queries:
                self.client.get(self.url)
            return len(queries)

        one = count()
        for _ in range(3):
            self.make_trip(invoice=self.invoice.id)

        self.assertEqual(count(), one)


class ConcurrentTotalTests(TransactionTestCase):
    def test_two_slips_changed_at_once_both_count(self):
        company = Company.objects.create(name="A", abn="1")
        car = Car.objects.create(
            name="Car", base_rate=1, extra_km_rate=1, extra_hr_rate=1
        )
        invoice = Invoice.objects.create(company=company)
        first, second = (
            DutySlip.objects.create(
                company=company,
                car=car,
                invoice=invoice,
                date="2025-06-01",
                start_kms=0,
                end_kms=1,
                row_total=100,
            )
            for _ in range(2)
        )
        totalled, finish = threading.Event(), threading.Event()

        def change(slip, amount, wait):
            try:
                with transaction.atomic():
                    DutySlip.objects.filter(pk=slip.pk).update(row_total=amount)
                    compute_invoice_total(Invoice.objects.get(pk=invoice.pk))
                    if wait:
                        totalled.set()
                        finish.wait(5)
            finally:
                connection.close()

        one = threading.Thread(target=change, args=(first, 110, True))
        two = threading.Thread(target=change, args=(second, 120, False))
        one.start()
        self.assertTrue(totalled.wait(5))
        two.start()
        two.join(1)  # it can't finish until the first one has
        finish.set()
        one.join(5)
        two.join(5)

        invoice.refresh_from_db()
        self.assertEqual(invoice.grand_total, 230)
