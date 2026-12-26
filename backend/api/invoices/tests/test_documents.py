from unittest import mock

from api.common.testing import Base
from api.common.testing_documents import cell_texts, pdf_html, table_rows, workbook
from api.models import BusinessSettings, Invoice


class InvoiceDocumentTests(Base):
    def setUp(self):
        super().setUp()
        BusinessSettings.objects.create(
            name="Biz",
            abn="1",
            address="x",
            phone="1",
            email="a@b.co",
            currency="INR",
        )
        self.invoice = Invoice.objects.create(company=self.company, party_name="Guest")
        # 8h20m and 100 km: 100 + 40 + 1.00 + bhatta 10 + parking 5
        self.make_trip(
            invoice=self.invoice.id, end_time="17:20", driver_bhatta=10, parking=5
        )
        self.url = f"/api/invoices/{self.invoice.id}/"

    def assert_sheet(self, sheet):
        (row,) = table_rows(sheet)
        self.assertEqual(
            row,
            {
                "Date": "01/06/2025",
                "Car Name": "Car",
                "Start KMs": 0,
                "End KMs": 100,
                "Total KMs": 100,
                "Extra KMs": 20,
                "Total Hrs": 8.33,
                "Extra Hrs Amt": 1,
                "Extra KMs Amt": 40,
                "Driver Bhatta": 10,
                "Basic Rate": 100,
                "Parking": 5,
                "Total Amount": 156,
            },
        )
        texts = cell_texts(sheet)
        self.assertIn("Grand Total: ₹156.00", texts)
        self.assertIn("One Hundred And Fifty Six Rupees Only", texts)
        self.assertIn("Guest Name: Guest", texts)

    def test_excel_values(self):
        self.assert_sheet(workbook(self.client.get(self.url + "excel/")).active)

    def test_bulk_excel_has_one_sheet_per_invoice(self):
        response = self.client.post(
            "/api/invoices/bulk-excel/", {"ids": [self.invoice.id]}, format="json"
        )
        book = workbook(response)
        self.assertEqual(book.sheetnames, [f"INV-{self.invoice.id:03}"])
        self.assert_sheet(book.active)

    def test_pdf_values(self):
        html = pdf_html(self.client, self.url + "pdf/")
        for value in ("8.33", "₹10.00", "₹5.00", "₹156.00", "Guest", "Biz"):
            self.assertIn(value, html)

    def test_bulk_pdf_renders_each_invoice_with_its_values(self):
        with mock.patch("api.invoices.pdf.HTML") as renderer:
            document = renderer.return_value.render.return_value
            document.pages = ["page"]
            document.copy.return_value.write_pdf.return_value = b"%PDF"
            response = self.client.post(
                "/api/invoices/bulk-pdf/", {"ids": [self.invoice.id]}, format="json"
            )
        self.assertEqual(response.content, b"%PDF")
        self.assertIn("₹156.00", renderer.call_args.kwargs["string"])
