import base64
from datetime import datetime, timezone
from unittest import mock

from api.common.testing import PNG_LOGO, Base
from api.models import BusinessSettings, Company, DutySlip, Invoice, Party


class BackupTests(Base):
    def setUp(self):
        super().setUp()
        BusinessSettings.objects.create(
            name="Biz",
            abn="1",
            address="x",
            phone="1",
            email="a@b.co",
            logo=PNG_LOGO,
            github_token="secret-token",
            github_username="me",
            github_repo="backups",
        )
        self.invoice = Invoice.objects.create(
            company=self.company, party=self.party, party_name="Guest"
        )
        Invoice.objects.filter(pk=self.invoice.pk).update(
            created_at=datetime(2024, 3, 1, tzinfo=timezone.utc)
        )
        self.make_trip(invoice=self.invoice.id)

    def backup(self):
        with mock.patch("api.backups.views.push_to_github"):
            return self.client.get("/api/backup/").json()

    def restore(self, data):
        return self.client.post("/api/restore/", data, format="json")

    def test_round_trip(self):
        data = self.backup()
        res = self.restore(data)
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(DutySlip.objects.get().party.name, "Guest")
        self.assertEqual(Invoice.objects.get().created_at.year, 2024)
        biz = BusinessSettings.objects.get()
        self.assertEqual(biz.github_token, "secret-token")
        self.assertEqual(biz.logo, PNG_LOGO)
        # New records must not collide with restored IDs
        Company.objects.create(name="C", abn="3")
        self.make_trip()

    def test_restore_brings_back_the_logo(self):
        data = self.backup()
        BusinessSettings.objects.update(logo=None)
        self.assertEqual(self.restore(data).status_code, 200)
        self.assertEqual(BusinessSettings.objects.get().logo, PNG_LOGO)

    def test_restore_ignores_a_logo_that_is_not_an_embedded_image(self):
        svg = base64.b64encode(
            b'<svg xmlns="http://www.w3.org/2000/svg">'
            b'<image href="http://internal.example/x"/></svg>'
        ).decode()
        data = self.backup()
        for logo in (
            "http://internal.example/x.png",
            "file:///etc/hosts",
            f"data:image/svg+xml;base64,{svg}",
            f"data:image/png;base64,{svg}",  # SVG labelled as PNG
            123,
        ):
            data["business_settings"][0]["logo"] = logo
            self.assertEqual(self.restore(data).status_code, 200)
            self.assertEqual(BusinessSettings.objects.get().logo, PNG_LOGO, logo)

    def test_old_backup_without_parties(self):
        data = self.backup()
        del data["parties"]
        for row in data["trips"]:
            for field in ("base_rate", "extra_km_rate", "extra_hr_rate"):
                del row[field]
        res = self.restore(data)
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(DutySlip.objects.get().party.name, "Guest")
        self.assertEqual(Invoice.objects.get().party.name, "Guest")
        self.assertEqual(DutySlip.objects.get().base_rate, 100)

    def test_old_backup_does_not_bring_back_an_old_token(self):
        data = self.backup()
        data["business_settings"][0]["github_token"] = "revoked-token"
        self.assertEqual(self.restore(data).status_code, 200)
        self.assertEqual(BusinessSettings.objects.get().github_token, "secret-token")

    def test_old_backup_with_a_blank_name_keeps_the_party(self):
        self.make_trip()
        data = self.backup()
        del data["parties"]
        data["trips"][0]["party_name"] = ""
        self.assertEqual(self.restore(data).status_code, 200)
        self.assertTrue(DutySlip.objects.filter(party__name="Guest").exists())

    def test_failed_restore_changes_nothing(self):
        data = self.backup()
        data["trips"][0]["car_id"] = 999999
        data["trips"][0]["no_such_field"] = 1
        res = self.restore(data)
        self.assertEqual(res.status_code, 400)
        self.assertEqual(DutySlip.objects.count(), 1)
        self.assertEqual(Party.objects.count(), 1)

    def test_token_is_never_returned(self):
        self.assertNotIn("secret-token", str(self.backup()))
        self.assertNotIn("github_token", self.client.get("/api/settings/").data)

    def test_github_restore_only_uses_the_configured_repo(self):
        for url in (
            "https://evil.example/x.json",
            "https://raw.githubusercontent.com/someone/else/x.json",
            "https://raw.githubusercontent.com/me/backups/../../else/x/main/b.json",
            "https://raw.githubusercontent.com/me/backups/%2e%2e/%2E%2E/else/b.json",
        ):
            with mock.patch("api.backups.github.http_requests.get") as get:
                res = self.client.post(
                    "/api/backup/github/restore/",
                    {"download_url": url},
                    format="json",
                )
            self.assertEqual(res.status_code, 400)
            get.assert_not_called()
