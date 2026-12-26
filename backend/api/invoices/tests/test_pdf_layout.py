"""The invoice PDF follows the in-app document (InvoiceSheet.vue)."""

from django.utils import timezone

from api.common.testing import Base
from api.common.testing_documents import pdf_html
from api.models import BusinessSettings, Invoice


class InvoicePdfLayoutTests(Base):
    def test_it_shows_what_the_screen_shows(self):
        BusinessSettings.objects.create(
            name="Sample Travels",
            abn="77",
            address="x",
            phone="1",
            email="a@b.co",
            currency="INR",
        )
        invoice = Invoice.objects.create(company=self.company, guest_name="Ann")
        self.make_duty_slip(invoice=invoice.id)

        html = pdf_html(self.client, f"/api/invoices/{invoice.id}/pdf/")

        raised = timezone.localtime(invoice.created_at).strftime("%d/%m/%Y")
        for text in (
            "<span>Sample</span>",
            "ABN: 77",
            invoice.number,
            raised,
            "Billed To",
            ">01/06/2025<",
            ">Regular<",
            ">8<",
            "<th>Amount</th>",
            "Thank you for your business.",
        ):
            self.assertIn(text, html)
        # Nothing the screen leaves out
        for text in ("Invoicely", "Payment:", "invoice-status"):
            self.assertNotIn(text, html)
