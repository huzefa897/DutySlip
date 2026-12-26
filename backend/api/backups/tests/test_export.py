from unittest import mock

from api.common.testing import Base
from api.models import BusinessSettings


class ExportTests(Base):
    def test_format(self):
        data = self.client.get("/api/backup/").json()
        self.assertEqual(data["version"], "1.0")
        self.assertEqual(
            set(data),
            {
                "version",
                "exported_at",
                "companies",
                "parties",
                "cars",
                "company_car_rates",
                "invoices",
                "trips",
                "business_settings",
            },
        )


class GitHubTests(Base):
    def setUp(self):
        super().setUp()
        BusinessSettings.objects.create(
            name="Biz",
            abn="1",
            address="x",
            phone="1",
            email="a@b.co",
            github_token="t",
            github_username="me",
            github_repo="backups",
        )

    def test_push(self):
        for code, expected in ((201, 200), (401, 500)):
            with mock.patch("api.views.http_requests.put") as put:
                put.return_value.status_code = code
                response = self.client.post("/api/backup/github/push/")
            self.assertEqual(response.status_code, expected)
            self.assertIn("/repos/me/backups/contents/backups/", put.call_args.args[0])

    def test_list_is_newest_first(self):
        files = [
            {"name": n, "path": n, "download_url": n, "size": 1, "sha": "x"}
            for n in ("2025-01-01.json", "2025-02-01.json")
        ]
        with mock.patch("api.views.http_requests.get") as get:
            get.return_value.status_code = 200
            get.return_value.json.return_value = files
            response = self.client.get("/api/backup/github/list/")
        self.assertEqual(
            [f["name"] for f in response.data],
            ["2025-02-01.json", "2025-01-01.json"],
        )
        self.assertNotIn("sha", response.data[0])
