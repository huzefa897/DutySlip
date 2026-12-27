from api.common.testing import Base
from api.models import Invoice


class InvoiceErrorTests(Base):
    def setUp(self):
        super().setUp()
        self.invoice = Invoice.objects.create(company=self.company)

    def assert_error(self, response, code, message):
        self.assertEqual(
            (response.status_code, response.data["error"]), (code, message)
        )

    def test_missing_invoice(self):
        url = "/api/invoices/999/"
        for response, message in (
            (self.client.get(url), "Invoice not found"),
            (self.client.get(url + "edit/"), "Invoice not found"),
            (self.client.post(url + "assign/"), "Invoice not found"),
            (self.client.post(url + "remove/1/"), "Not found"),
            (self.client.patch(url + "status/"), "Not found"),
            (self.client.patch(url + "payment-status/"), "Not found"),
            (self.client.get(url + "pdf/"), "Not found"),
        ):
            self.assert_error(response, 404, message)
        self.assertEqual(self.client.get(url + "excel/").status_code, 404)

    def test_bad_status_values(self):
        url = f"/api/invoices/{self.invoice.id}/"
        self.assert_error(
            self.client.patch(url + "status/", {"status": "x"}), 400, "Invalid status"
        )
        self.assert_error(
            self.client.patch(url + "payment-status/", {"payment_status": "x"}),
            400,
            "Invalid payment status",
        )

    def test_assign_rejects_the_other_duty_type(self):
        duty_slip = self.make_duty_slip(duty_type="outstation")
        response = self.client.post(
            f"/api/invoices/{self.invoice.id}/assign/",
            {"duty_slip_ids": [duty_slip.id]},
            format="json",
        )
        self.assert_error(
            response, 400, "Selected duty slips must match the invoice duty type."
        )

    def test_assign_will_not_take_from_a_finalised_invoice(self):
        duty_slip = self.make_duty_slip(invoice=self.invoice.id)
        Invoice.objects.filter(pk=self.invoice.pk).update(status="finalised")
        other = Invoice.objects.create(company=self.company)
        response = self.client.post(
            f"/api/invoices/{other.id}/assign/",
            {"duty_slip_ids": [duty_slip.id]},
            format="json",
        )
        self.assert_error(
            response, 400, "A selected duty slip is already on a finalised invoice."
        )

    def test_bulk_exports_with_nothing_to_export(self):
        for kind in ("excel", "pdf"):
            url = f"/api/invoices/bulk-{kind}/"
            self.assert_error(
                self.client.post(url, {"ids": []}, format="json"),
                400,
                "No invoice IDs provided.",
            )
        self.assert_error(
            self.client.post("/api/invoices/bulk-pdf/", {"ids": [999]}, format="json"),
            404,
            "No valid invoices found.",
        )
