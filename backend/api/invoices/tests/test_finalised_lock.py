from api.common.testing import Base
from api.models import DutySlip, Invoice


class FinalisedLockTests(Base):
    def setUp(self):
        super().setUp()
        self.invoice = Invoice.objects.create(company=self.company)
        self.slip = self.make_duty_slip(invoice=self.invoice.id)
        self.set_status("finalised")

    def set_status(self, value):
        res = self.client.patch(
            f"/api/invoices/{self.invoice.id}/status/",
            {"status": value},
            format="json",
        )
        self.assertEqual(res.status_code, 200)

    def assert_locked(self, response):
        self.assertEqual(response.status_code, 400, response)
        self.slip.refresh_from_db()
        self.assertEqual(self.slip.invoice_id, self.invoice.id)
        self.assertEqual(self.slip.parking, 0)

    def test_its_duty_slips_cannot_be_edited(self):
        data = self.payload(invoice=self.invoice.id, parking=50)
        for url in (
            f"/api/duty-slips/{self.slip.id}/",
            f"/api/invoices/{self.invoice.id}/edit/{self.slip.id}/",
        ):
            self.assert_locked(self.client.put(url, data, format="json"))

    def test_its_duty_slips_cannot_be_deleted_or_removed(self):
        self.assert_locked(self.client.delete(f"/api/duty-slips/{self.slip.id}/"))
        self.assert_locked(
            self.client.delete(f"/api/invoices/{self.invoice.id}/edit/{self.slip.id}/")
        )
        self.assert_locked(
            self.client.post(f"/api/invoices/{self.invoice.id}/remove/{self.slip.id}/")
        )

    def test_it_cannot_be_deleted(self):
        res = self.client.delete(f"/api/invoices/{self.invoice.id}/")
        self.assertEqual(res.status_code, 400)
        self.assertTrue(Invoice.objects.filter(pk=self.invoice.id).exists())

    def test_reopening_unlocks_it(self):
        self.set_status("draft")
        res = self.client.delete(f"/api/duty-slips/{self.slip.id}/")
        self.assertEqual(res.status_code, 204)
        self.assertFalse(DutySlip.objects.filter(pk=self.slip.id).exists())
