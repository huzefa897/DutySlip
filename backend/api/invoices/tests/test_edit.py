from decimal import Decimal

from api.common.testing import Base
from api.models import DutySlip, Invoice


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
