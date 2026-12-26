"""Data saved under the old names survives the migrations that rename them."""

from datetime import date

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

BEFORE_RENAMES = [("api", "0013_dutyslip_rates")]


def migrate(targets):
    executor = MigrationExecutor(connection)
    executor.migrate(targets)
    executor.loader.build_graph()
    return executor.loader.project_state(targets).apps


class RenameMigrationTests(TransactionTestCase):
    def tearDown(self):
        migrate(MigrationExecutor(connection).loader.graph.leaf_nodes())

    def test_existing_records_keep_their_values(self):
        old = migrate(BEFORE_RENAMES)
        company = old.get_model("api", "Company").objects.create(name="A", abn="1")
        car = old.get_model("api", "Car").objects.create(
            name="Camry", base_rate=100, extra_km_rate=2, extra_hr_rate=3
        )
        party = old.get_model("api", "Party").objects.create(
            company=company, name="Ann"
        )
        invoice = old.get_model("api", "Invoice").objects.create(
            company=company, party=party, party_name="Ann", grand_total=75
        )
        old.get_model("api", "CompanyCarRate").objects.create(
            company=company, car=car, base_rate=90
        )
        old.get_model("api", "DutySlip").objects.create(
            invoice=invoice,
            company=company,
            party=party,
            party_name="Ann",
            date=date(2025, 1, 1),
            car=car,
            start_kms=0,
            end_kms=10,
            row_total=75,
            trip_type="regular",
        )

        old.get_model("api", "BusinessSettings").objects.create(
            name="Biz", abn="1", address="x", phone="1", email="a@b.co"
        )

        new = migrate(MigrationExecutor(connection).loader.graph.leaf_nodes())

        slip = new.get_model("api", "DutySlip").objects.get()
        self.assertEqual((slip.guest.name, slip.guest_name), ("Ann", "Ann"))
        self.assertEqual(slip.invoice.guest.name, "Ann")
        self.assertEqual(slip.invoice.guest_name, "Ann")
        self.assertEqual(slip.duty_type, "regular")
        self.assertEqual(slip.invoice.duty_type, "regular")
        self.assertEqual(slip.invoice.duty_slips.get(), slip)
        self.assertEqual((slip.amount, slip.invoice.total), (75, 75))
        # Invoices issued before numbers were stored keep the one they showed
        number = f"786/110/{slip.invoice.created_at.year}{slip.invoice.id:03}"
        self.assertEqual(
            (slip.invoice.number, slip.invoice.serial), (number, slip.invoice.id)
        )
        self.assertEqual(slip.company.company_rates.get().base_rate, 90)
        self.assertEqual((slip.car_name, slip.company_name), ("Camry", "A"))
        self.assertEqual(
            (slip.invoice.company_name, slip.invoice.company_abn), ("A", "1")
        )
        self.assertEqual(
            (slip.business.name, slip.invoice.business.name), ("Biz", "Biz")
        )
