from unittest import mock

from api.backups.github import download
from api.common.testing import Base
from api.models import BusinessSettings


class ExportTests(Base):
    def test_format(self):
        data = self.client.get("/api/backup/").json()
        self.assertEqual(data["version"], "2.0")
        self.assertEqual(
            set(data),
            {
                "version",
                "audit_entries",
                "exported_at",
                "companies",
                "guests",
                "cars",
                "company_rates",
                "business_snapshots",
                "invoices",
                "duty_slips",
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
            with mock.patch("api.backups.github.http_requests.put") as put:
                put.return_value.status_code = code
                response = self.client.post("/api/backup/github/push/")
            self.assertEqual(response.status_code, expected)
            self.assertIn("/repos/me/backups/contents/backups/", put.call_args.args[0])

    def test_list_is_newest_first(self):
        files = [
            {"name": n, "path": n, "download_url": n, "size": 1, "sha": "x"}
            for n in ("2025-01-01.json", "2025-02-01.json")
        ]
        with mock.patch("api.backups.github.http_requests.get") as get:
            get.return_value.status_code = 200
            get.return_value.json.return_value = files
            response = self.client.get("/api/backup/github/list/")
        self.assertEqual(
            [f["name"] for f in response.data],
            ["2025-02-01.json", "2025-01-01.json"],
        )
        self.assertNotIn("sha", response.data[0])

    def test_downloading_a_backup_also_pushes_it_when_configured(self):
        with mock.patch("api.backups.github.http_requests.put") as put:
            put.return_value.status_code = 201
            response = self.client.get("/api/backup/")
        self.assertIn("dutyslip-backup-", response["Content-Disposition"])
        self.assertEqual(put.call_args.kwargs["headers"]["Authorization"], "token t")

    def test_download_never_sends_the_token_elsewhere(self):
        biz = BusinessSettings.objects.first()
        with mock.patch("api.backups.github.http_requests.get") as get:
            with self.assertRaises(ValueError):
                download(biz, "http://169.254.169.254/latest/meta-data/")
        get.assert_not_called()

    def test_restore_from_github_downloads_and_restores(self):
        with mock.patch("api.backups.views.push_to_github"):
            data = self.client.get("/api/backup/").json()
        url = "https://raw.githubusercontent.com/me/backups/main/backups/a.json"
        with mock.patch("api.backups.github.http_requests.get") as get:
            get.return_value.status_code = 200
            get.return_value.json.return_value = data
            response = self.client.post(
                "/api/backup/github/restore/", {"download_url": url}, format="json"
            )
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["message"], "Restore successful.")
        self.assertEqual(get.call_args.args[0], url)
        self.assertEqual(get.call_args.kwargs["headers"]["Authorization"], "token t")

    def test_github_failures(self):
        url = "https://raw.githubusercontent.com/me/backups/main/a.json"
        with mock.patch("api.backups.github.http_requests.get") as get:
            get.return_value.status_code = 404
            listing = self.client.get("/api/backup/github/list/")
            download = self.client.post(
                "/api/backup/github/restore/", {"download_url": url}, format="json"
            )
            get.return_value.status_code = 200
            get.return_value.json.side_effect = ValueError
            garbled = self.client.post(
                "/api/backup/github/restore/", {"download_url": url}, format="json"
            )
        self.assertEqual(
            (listing.status_code, listing.data["error"]),
            (500, "Could not fetch backups from GitHub."),
        )
        self.assertEqual(
            (download.status_code, download.data["error"]),
            (500, "Could not download backup from GitHub."),
        )
        self.assertEqual(
            (garbled.status_code, garbled.data["error"]),
            (400, "Invalid backup file."),
        )
        missing = self.client.post("/api/backup/github/restore/", {}, format="json")
        self.assertEqual(missing.data["error"], "No download_url provided.")

    def test_without_github_configured(self):
        BusinessSettings.objects.update(github_token=None)
        for response, error in (
            (
                self.client.post("/api/backup/github/push/"),
                "GitHub not configured in settings.",
            ),
            (self.client.get("/api/backup/github/list/"), "GitHub not configured."),
            (
                self.client.post("/api/backup/github/restore/"),
                "GitHub not configured.",
            ),
        ):
            self.assertEqual(
                (response.status_code, response.data["error"]), (400, error)
            )

    def test_unusable_restore_files_are_refused(self):
        garbled = self.client.post(
            "/api/restore/", "not json", content_type="application/json"
        )
        self.assertEqual(garbled.data["error"], "Invalid JSON file.")
        old = self.client.post("/api/restore/", {"version": "0.9"}, format="json")
        self.assertEqual(old.data["error"], "Incompatible backup version.")
