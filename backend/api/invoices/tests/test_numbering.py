from api.common.testing import Base
from api.common.testing_documents import pdf_html
from api.models import BusinessSettings, Invoice


class InvoiceNumberTests(Base):
    def setUp(self):
        super().setUp()
        self.settings = BusinessSettings.objects.create(
            name="Me", abn="1", address="x", phone="1", email="a@b.co"
        )

    def create(self):
        res = self.client.post(
            "/api/invoices/", {"company": self.company.id}, format="json"
        )
        self.assertEqual(res.status_code, 201, res.data)
        return res.data

    def set_prefix(self, prefix):
        res = self.client.patch(
            "/api/settings/", {"invoice_prefix": prefix}, format="json"
        )
        self.assertEqual(res.status_code, 200, res.data)

    def test_numbers_are_the_prefix_and_a_running_serial(self):
        self.assertEqual(self.create()["number"], "ST/786/001")
        self.assertEqual(self.create()["number"], "ST/786/002")

    def test_a_new_prefix_leaves_issued_numbers_and_continues_the_serial(self):
        first = self.create()
        self.set_prefix("AB/")

        self.assertEqual(self.create()["number"], "AB/002")
        self.assertEqual(Invoice.objects.get(pk=first["id"]).number, "ST/786/001")

    def test_the_number_cannot_be_chosen_or_changed(self):
        res = self.client.post(
            "/api/invoices/",
            {"company": self.company.id, "number": "X1", "serial": 9},
            format="json",
        )
        self.assertEqual(res.data["number"], "ST/786/001")

    def test_it_is_printed_on_the_pdf(self):
        invoice = self.create()
        html = pdf_html(self.client, f"/api/invoices/{invoice['id']}/pdf/")
        self.assertIn("ST/786/001", html)
