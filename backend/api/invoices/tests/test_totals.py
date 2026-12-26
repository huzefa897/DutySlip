from api.common.testing import Base
from api.models import Invoice


class RetotalTests(Base):
    def setUp(self):
        super().setUp()
        self.invoice = Invoice.objects.create(company=self.company)
        self.first = self.make_trip(invoice=self.invoice.id)
        self.second = self.make_trip(invoice=self.invoice.id, parking=10)

    def total(self):
        return Invoice.objects.get(pk=self.invoice.pk).grand_total

    def test_total_is_the_sum_of_the_duty_slips(self):
        self.assertEqual(self.total(), self.first.row_total + self.second.row_total)

    def test_removing_a_duty_slip_retotals(self):
        url = f"/api/invoices/{self.invoice.id}/remove/{self.second.id}/"
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(self.total(), self.first.row_total)

    def test_deleting_a_duty_slip_retotals(self):
        response = self.client.delete(f"/api/trips/{self.second.id}/")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.total(), self.first.row_total)
