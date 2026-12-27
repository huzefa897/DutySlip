from api.common.testing import PNG_LOGO, Base
from api.common.testing_documents import cell_texts, pdf_html, workbook
from api.models import BusinessSettings, BusinessSnapshot


class SnapshotTests(Base):
    def setUp(self):
        super().setUp()
        self.settings = BusinessSettings.objects.create(
            name="Old Biz",
            abn="1",
            address="Old Street",
            phone="1",
            email="a@b.co",
            logo=PNG_LOGO,
            currency="INR",
        )
        res = self.client.post(
            "/api/invoices/", {"company": self.company.id}, format="json"
        )
        self.url = f"/api/invoices/{res.data['id']}/"
        self.slip = self.make_duty_slip(invoice=res.data["id"])

    def rename_everything(self):
        self.company.name, self.company.abn = "New Co", "999"
        self.company.save()
        self.car.name = "New Car"
        self.car.save()
        BusinessSettings.objects.update(
            name="New Biz", address="New Street", logo=None, currency="USD"
        )

    def assert_old(self, data):
        self.assertEqual(data["company_name"], "A")
        self.assertEqual(data["business_details"]["name"], "Old Biz")
        self.assertEqual(data["business_details"]["logo"], PNG_LOGO)
        self.assertEqual(data["business_details"]["currency"], "INR")

    def test_later_changes_leave_existing_records_alone(self):
        self.rename_everything()

        invoice = self.client.get(self.url).data
        self.assert_old(invoice)
        self.assertEqual(invoice["company_abn"], "1")
        self.assertEqual(invoice["duty_slips"][0]["car_name"], "Car")

        slip = self.client.get(f"/api/duty-slips/{self.slip.id}/").data
        self.assert_old(slip)
        self.assertEqual(slip["car_name"], "Car")

        self.assert_old(self.client.get(self.url + "edit/").data["invoice"])
        self.assert_old(self.client.get(f"/api/duty-slips/?ids={self.slip.id}").data[0])

    def test_documents_use_the_stored_details(self):
        self.rename_everything()

        html = pdf_html(self.client, self.url + "pdf/")
        for text in ("<span>Old</span>", "Old Street", "₹", ">A<", "Car"):
            self.assertIn(text, html)
        for text in ("<span>New</span>", "New Co", "New Car"):
            self.assertNotIn(text, html)

        texts = cell_texts(workbook(self.client.get(self.url + "excel/")).active)
        self.assertIn("Old Biz", texts)
        self.assertNotIn("New Co", texts)

    def test_editing_a_draft_slip_keeps_them_unless_the_car_changes(self):
        self.rename_everything()
        url = f"/api/duty-slips/{self.slip.id}/"
        invoice = int(self.url.split("/")[-2])

        res = self.client.put(
            url, self.payload(invoice=invoice, parking=5), format="json"
        )
        self.assertEqual((res.data["car_name"], res.data["company_name"]), ("Car", "A"))

        other = type(self.car).objects.create(
            name="Van", base_rate=1, extra_km_rate=1, extra_hr_rate=1
        )
        res = self.client.put(
            url, self.payload(invoice=invoice, car=other.id), format="json"
        )
        self.assertEqual(res.data["car_name"], "Van")

    def test_identical_business_details_are_saved_once(self):
        self.make_duty_slip()
        self.assertEqual(BusinessSnapshot.objects.count(), 1)

        BusinessSettings.objects.update(name="New Biz")
        self.make_duty_slip()
        self.assertEqual(BusinessSnapshot.objects.count(), 2)
