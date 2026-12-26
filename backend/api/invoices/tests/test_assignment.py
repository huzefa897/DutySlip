from api.common.testing import Base
from api.models import Invoice


class AssignmentTests(Base):
    def test_assign_rejects_other_company_and_finalised(self):
        duty_slip = self.make_duty_slip()
        wrong = Invoice.objects.create(company=self.other)
        closed = Invoice.objects.create(company=self.company, status="finalised")
        for invoice in (wrong, closed):
            res = self.client.post(
                f"/api/invoices/{invoice.id}/assign/",
                {"duty_slip_ids": [duty_slip.id]},
                format="json",
            )
            self.assertEqual(res.status_code, 400)
        res = self.client.post(
            "/api/duty-slips/", self.payload(invoice=closed.id), format="json"
        )
        self.assertEqual(res.status_code, 400)

    def test_moving_a_duty_slip_updates_the_old_total(self):
        duty_slip = self.make_duty_slip()
        first = Invoice.objects.create(company=self.company)
        second = Invoice.objects.create(company=self.company)
        for invoice in (first, second):
            self.client.post(
                f"/api/invoices/{invoice.id}/assign/",
                {"duty_slip_ids": [duty_slip.id]},
                format="json",
            )
        first.refresh_from_db()
        self.assertEqual(first.total, 0)
