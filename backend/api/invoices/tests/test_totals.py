import threading

from django.db import connection, transaction
from django.test import TransactionTestCase

from api.common.testing import Base
from api.duty_slips.services import compute_invoice_total
from api.models import Car, Company, DutySlip, Invoice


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
