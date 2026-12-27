from datetime import datetime, timezone
from unittest import mock

from django.test import SimpleTestCase

from api.common.testing import PNG_LOGO, Base
from api.models import Invoice
from api.common.pdf import DocumentURLFetcher


class InvoiceReferenceTests(Base):
    def test_the_reference_is_the_stored_number_whatever_the_date(self):
        invoice = Invoice.objects.create(company=self.company)
        Invoice.objects.filter(pk=invoice.pk).update(
            created_at=datetime(2024, 3, 1, tzinfo=timezone.utc)
        )
        res = self.client.get(f"/api/invoices/{invoice.id}/excel/")
        # Slashes can't be in a file name
        expected = invoice.number.replace("/", "-")
        self.assertIn(f"invoice-{expected}.xlsx", res["Content-Disposition"])


class PdfFetcherTests(SimpleTestCase):
    def test_only_embedded_data_and_google_fonts_are_fetched(self):
        fetcher = DocumentURLFetcher()
        with mock.patch("weasyprint.urls.URLFetcher.fetch") as fetch:
            for url in (
                PNG_LOGO,
                "https://fonts.googleapis.com/css2?family=Montserrat",
                "https://fonts.gstatic.com/s/font.woff2",
            ):
                fetcher.fetch(url)
            self.assertEqual(fetch.call_count, 3)

            for url in (
                "file:///etc/hosts",
                "ftp://internal.example/x",
                "http://internal.example/x",
                "http://fonts.googleapis.com/css",
                "https://fonts.googleapis.com.evil.example/css",
                "https://fonts.googleapis.com@evil.example/css",
            ):
                with self.assertRaises(ValueError, msg=url):
                    fetcher.fetch(url)
            self.assertEqual(fetch.call_count, 3)
