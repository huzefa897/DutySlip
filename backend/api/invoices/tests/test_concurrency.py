"""Changes that arrive while another one is still being saved."""

from rest_framework.test import APIClient, APITransactionTestCase

from api.common.testing import Fixtures, overlap
from api.duty_slips.services import compute_invoice_total
from api.models import DutySlip, Invoice


class FinalisingTests(Fixtures, APITransactionTestCase):
    def setUp(self):
        super().setUp()
        self.invoice = Invoice.objects.create(company=self.company)
        self.slip = self.make_duty_slip(invoice=self.invoice.id)
        self.url = f"/api/invoices/{self.invoice.id}/"

    def while_finalising(self, method, url, data=None):
        def finalise():
            APIClient().patch(f"{self.url}status/", {"status": "finalised"})

        def change():
            return getattr(APIClient(), method)(url, data, format="json")

        return overlap(finalise, change)

    def assert_refused(self, response):
        self.assertEqual(response.status_code, 400, response.data)
        self.slip.refresh_from_db()
        self.assertEqual(self.slip.invoice_id, self.invoice.id)
        self.assertEqual(self.slip.parking, 0)
        self.assertIsNone(Invoice.all_objects.get(pk=self.invoice.pk).deleted_at)

    def test_a_duty_slip_cannot_be_deleted(self):
        url = f"/api/duty-slips/{self.slip.id}/"
        self.assert_refused(self.while_finalising("delete", url))
        self.assertTrue(DutySlip.objects.filter(pk=self.slip.pk).exists())

    def test_a_duty_slip_cannot_be_edited(self):
        url = f"/api/duty-slips/{self.slip.id}/"
        data = self.payload(invoice=self.invoice.id, parking=50)
        self.assert_refused(self.while_finalising("put", url, data))

    def test_a_duty_slip_cannot_be_added(self):
        data = self.payload(invoice=self.invoice.id)
        response = self.while_finalising("post", "/api/duty-slips/", data)
        self.assertEqual(response.status_code, 400, response.data)
        self.assertEqual(DutySlip.objects.count(), 1)

    def test_a_duty_slip_cannot_be_assigned(self):
        spare = self.make_duty_slip()
        data = {"duty_slip_ids": [spare.id]}
        response = self.while_finalising("post", f"{self.url}assign/", data)
        self.assertEqual(response.status_code, 400, response.data)
        spare.refresh_from_db()
        self.assertIsNone(spare.invoice_id)

    def test_a_duty_slip_cannot_be_removed(self):
        url = f"{self.url}remove/{self.slip.id}/"
        self.assert_refused(self.while_finalising("post", url))

    def test_the_invoice_cannot_be_deleted(self):
        self.assert_refused(self.while_finalising("delete", self.url))


class RetotallingTests(Fixtures, APITransactionTestCase):
    def test_a_status_change_keeps_a_total_saved_meanwhile(self):
        invoice = Invoice.objects.create(company=self.company)
        slip = self.make_duty_slip(invoice=invoice.id)

        def retotal():
            DutySlip.objects.filter(pk=slip.pk).update(amount=999)
            compute_invoice_total(Invoice.objects.get(pk=invoice.pk))

        for field, value in (("status", "finalised"), ("payment_status", "paid")):
            DutySlip.objects.filter(pk=slip.pk).update(amount=1)
            compute_invoice_total(invoice)
            url = f"/api/invoices/{invoice.id}/{field.replace('_', '-')}/"
            response = overlap(retotal, lambda: APIClient().patch(url, {field: value}))
            self.assertEqual(response.status_code, 200, response.data)
            invoice.refresh_from_db()
            self.assertEqual(invoice.total, 999, field)
            self.assertEqual(getattr(invoice, field), value)


class OverlapHelperTests(APITransactionTestCase):
    """The tests above are only worth something if a broken run fails loudly."""

    def broken(self):
        raise ValueError("boom")

    def test_a_failure_in_either_change_is_raised(self):
        for first, second in ((self.broken, lambda: 1), (lambda: 1, self.broken)):
            with self.assertRaisesMessage(ValueError, "boom"):
                overlap(first, second)

    def test_the_second_result_is_returned(self):
        self.assertEqual(overlap(lambda: 0, lambda: 2), 2)
