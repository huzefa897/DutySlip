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
