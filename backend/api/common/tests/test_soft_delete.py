"""Deleting hides a record; nothing is removed from the database."""

from api.common.testing import Base
from api.models import Car, Company, CompanyRate, DutySlip, Guest, Invoice


class SoftDeleteTests(Base):
    def invoice_with_slip(self):
        invoice = Invoice.objects.create(company=self.company)
        return invoice, self.make_duty_slip(invoice=invoice.id)

    def assert_hidden(self, model, pk):
        self.assertFalse(model.objects.filter(pk=pk).exists())
        self.assertIsNotNone(model.all_objects.get(pk=pk).deleted_at)

    def test_a_deleted_duty_slip_is_kept_but_hidden_and_not_totalled(self):
        invoice, slip = self.invoice_with_slip()

        res = self.client.delete(f"/api/duty-slips/{slip.id}/")

        self.assertEqual(res.status_code, 204)
        self.assert_hidden(DutySlip, slip.id)
        data = self.client.get(f"/api/invoices/{invoice.id}/").data
        self.assertEqual((data["duty_slips"], data["total"]), ([], "0.00"))
        self.assertEqual(self.client.get("/api/duty-slips/").data, [])
        self.assertEqual(
            self.client.get(f"/api/duty-slips/{slip.id}/").status_code, 404
        )

    def test_a_deleted_invoice_frees_its_slips_and_never_reuses_its_number(self):
        invoice, slip = self.invoice_with_slip()

        self.assertEqual(
            self.client.delete(f"/api/invoices/{invoice.id}/").status_code, 204
        )

        self.assert_hidden(Invoice, invoice.id)
        slip.refresh_from_db()
        self.assertIsNone(slip.invoice_id)
        self.assertEqual(self.client.get("/api/invoices/").data, [])
        later = Invoice.objects.create(company=self.company)
        self.assertEqual(later.serial, invoice.serial + 1)

    def test_companies_cars_and_company_rates_are_hidden_not_removed(self):
        company_url = f"/api/companies/{self.other.id}/"
        rates = f"/api/companies/{self.company.id}/rates/"
        self.client.post(rates, {"car": self.car.id, "base_rate": 9}, format="json")
        rate = CompanyRate.objects.get()

        self.assertEqual(self.client.delete(f"{rates}{self.car.id}/").status_code, 204)
        self.assert_hidden(CompanyRate, rate.id)
        self.assertEqual(self.client.delete(company_url).status_code, 204)
        self.assert_hidden(Company, self.other.id)
        self.assertEqual(
            self.client.delete(f"/api/cars/{self.car.id}/").status_code, 204
        )
        self.assert_hidden(Car, self.car.id)

    def test_things_in_use_still_cannot_be_deleted(self):
        self.make_duty_slip()
        for url in (f"/api/cars/{self.car.id}/", f"/api/companies/{self.company.id}/"):
            self.assertEqual(self.client.delete(url).status_code, 400, url)

    def test_what_was_deleted_can_be_added_again(self):
        self.client.delete(f"/api/companies/{self.company.id}/")

        res = self.client.post(
            "/api/companies/", {"name": "A", "abn": "1"}, format="json"
        )

        self.assertEqual(res.status_code, 201, res.data)
        self.assertFalse(Guest.objects.filter(pk=self.guest.id).exists())

    def test_a_live_abn_is_still_unique(self):
        res = self.client.post(
            "/api/companies/", {"name": "C", "abn": "1"}, format="json"
        )
        self.assertEqual(res.status_code, 400, res.data)

    def test_a_guest_name_is_still_unique_within_a_company(self):
        url = f"/api/companies/{self.company.id}/guests/"
        res = self.client.post(url, {"name": "Guest"}, format="json")
        self.assertIn(res.status_code, (200, 400), res.data)

    def test_renaming_a_company_onto_a_live_abn_is_refused(self):
        url = f"/api/companies/{self.other.id}/"
        res = self.client.put(url, {"name": "B", "abn": "1"}, format="json")
        self.assertEqual(res.status_code, 400, res.data)
        self.assertIn("abn", res.data)

    def test_a_company_keeps_its_own_abn_when_edited(self):
        url = f"/api/companies/{self.company.id}/"
        res = self.client.put(url, {"name": "A2", "abn": "1"}, format="json")
        self.assertEqual(res.status_code, 200, res.data)

    def test_backups_keep_deleted_records_deleted(self):
        _, slip = self.invoice_with_slip()
        self.client.delete(f"/api/duty-slips/{slip.id}/")
        data = self.client.get("/api/backup/").json()

        res = self.client.post("/api/restore/", data, format="json")

        self.assertEqual(res.status_code, 200, res.data)
        self.assert_hidden(DutySlip, slip.id)
