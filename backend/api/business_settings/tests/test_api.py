from django.core.files.uploadedfile import SimpleUploadedFile

from api.common.testing import Base
from api.models import BusinessSettings


class BusinessSettingsContractTests(Base):
    def test_fields_and_update(self):
        self.assertEqual(self.client.get("/api/settings/").status_code, 404)
        BusinessSettings.objects.create(
            name="Biz", abn="1", address="x", phone="1", email="a@b.co"
        )
        response = self.client.patch("/api/settings/", {"currency": "INR"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["currency"], "INR")
        self.assertEqual(
            set(response.data),
            {
                "id",
                "invoice_prefix",
                "name",
                "abn",
                "address",
                "phone",
                "email",
                "logo",
                "currency",
                "github_username",
                "github_repo",
            },
        )

    def test_an_uploaded_logo_is_stored_as_a_data_url(self):
        BusinessSettings.objects.create(
            name="Biz", abn="1", address="x", phone="1", email="a@b.co"
        )
        logo = SimpleUploadedFile("logo.png", b"abc", content_type="image/png")
        response = self.client.patch(
            "/api/settings/", {"logo": logo, "name": "New"}, format="multipart"
        )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["logo"], "data:image/png;base64,YWJj")
        self.assertEqual(response.data["name"], "New")
