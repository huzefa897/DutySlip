from contextlib import contextmanager
from io import BytesIO
from unittest import mock
from zipfile import ZipFile

from api.common.testing import Base
from api.models import BusinessSettings, Invoice


class ZipTests(Base):
    def setUp(self):
        super().setUp()
        BusinessSettings.objects.create(
            name="Old Biz",
            abn="1",
            address="x",
            phone="1",
            email="a@b.co",
            currency="INR",
        )
        self.invoice = Invoice.objects.create(company=self.company)

    @contextmanager
    def renderer(self):
        with mock.patch("api.common.pdf.HTML") as html:
            html.return_value.render.return_value.write_pdf.return_value = b"%PDF"
            yield html

    def download(self):
        with self.renderer() as html:
            res = self.client.get(f"/api/invoices/{self.invoice.id}/zip/")
        self.assertEqual(res.status_code, 200)
        pages = [call.kwargs["string"] for call in html.call_args_list]
        return res, ZipFile(BytesIO(res.content)).namelist(), pages

    def test_it_holds_the_invoice_and_its_duty_slips(self):
        for day in (1, 2, 3):
            self.make_duty_slip(invoice=self.invoice.id, date=f"2025-06-0{day}")
        self.make_duty_slip()  # on no invoice
        BusinessSettings.objects.update(name="New Biz", currency="USD")

        res, names, (invoice_html, slips_html) = self.download()

        number = self.invoice.number.replace("/", "-")
        self.assertEqual(res["Content-Type"], "application/zip")
        self.assertIn(f'filename="invoice-{number}.zip"', res["Content-Disposition"])
        self.assertEqual(names, [f"invoice-{number}.pdf", f"duty-slips-{number}.pdf"])
        self.assertIn(self.invoice.number, invoice_html)
        # Two slips to an A4 page, with what they were created with
        self.assertEqual(slips_html.count('class="pair"'), 2)
        self.assertEqual(slips_html.count('class="slip"'), 3)
        # Vehicle, guest, journey and charges are set apart on each slip
        self.assertEqual(slips_html.count('class="group"'), 12)
        for text in (
            "<span>Old</span>",
            "₹140.00",
            "01/06/2025",
            "Guest",
            "Car",
            "09:00",
        ):
            self.assertIn(text, slips_html)
        self.assertNotIn("<span>New</span>", slips_html)

    def test_an_invoice_without_slips_has_just_the_invoice(self):
        _, names, pages = self.download()
        self.assertEqual((len(names), len(pages)), (1, 1))

    def test_a_missing_invoice_is_not_found(self):
        self.assertEqual(self.client.get("/api/invoices/999/zip/").status_code, 404)
