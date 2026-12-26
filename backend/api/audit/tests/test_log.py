from api.common.testing import Base
from api.models import AuditEntry, BusinessSettings, Invoice


class AuditLogTests(Base):
    def entries(self, record_type):
        return list(
            AuditEntry.objects.filter(record_type=record_type)
            .order_by("id")
            .values_list("action", flat=True)
        )

    def test_a_duty_slip_is_logged_through_its_life(self):
        slip = self.make_duty_slip()
        url = f"/api/duty-slips/{slip.id}/"
        self.client.put(url, self.payload(parking=1), format="json")
        self.client.delete(url)

        self.assertEqual(self.entries("duty_slip"), ["created", "updated", "deleted"])

    def test_every_invoice_status_change_is_logged(self):
        res = self.client.post(
            "/api/invoices/", {"company": self.company.id}, format="json"
        )
        url = f"/api/invoices/{res.data['id']}/"
        for path, body in (
            ("status/", {"status": "finalised"}),
            ("status/", {"status": "finalised"}),  # no change, so no entry
            ("payment-status/", {"payment_status": "paid"}),
            ("payment-status/", {"payment_status": "unpaid"}),
            ("status/", {"status": "draft"}),
        ):
            self.client.patch(url + path, body, format="json")
        self.client.delete(url)

        self.assertEqual(
            self.entries("invoice"),
            ["created", "finalised", "paid", "unpaid", "reopened", "deleted"],
        )

    def test_assigning_and_removing_are_logged_on_the_slip(self):
        invoice = Invoice.objects.create(company=self.company)
        slip = self.make_duty_slip()
        self.client.post(
            f"/api/invoices/{invoice.id}/assign/",
            {"duty_slip_ids": [slip.id]},
            format="json",
        )
        self.client.post(f"/api/invoices/{invoice.id}/remove/{slip.id}/")

        self.assertEqual(self.entries("duty_slip"), ["created", "assigned", "removed"])

    def test_companies_cars_rates_and_settings_are_logged(self):
        BusinessSettings.objects.create(
            name="Biz", abn="1", address="x", phone="1", email="a@b.co"
        )
        self.client.patch("/api/settings/", {"currency": "INR"})
        self.client.post("/api/companies/", {"name": "C", "abn": "3"})
        self.client.post(
            f"/api/companies/{self.company.id}/rates/",
            {"car": self.car.id, "base_rate": 9},
            format="json",
        )
        self.client.delete(f"/api/companies/{self.other.id}/")

        self.assertEqual(self.entries("business_settings"), ["updated"])
        self.assertEqual(self.entries("company"), ["created", "deleted"])
        self.assertEqual(self.entries("company_rate"), ["created"])

    def test_a_refused_change_is_not_logged(self):
        invoice = Invoice.objects.create(company=self.company)
        self.client.patch(
            f"/api/invoices/{invoice.id}/status/", {"status": "x"}, format="json"
        )
        self.assertEqual(self.entries("invoice"), [])

    def test_an_invoice_says_when_its_statuses_last_changed(self):
        res = self.client.post(
            "/api/invoices/", {"company": self.company.id}, format="json"
        )
        url = f"/api/invoices/{res.data['id']}/"
        self.client.patch(
            url + "payment-status/", {"payment_status": "paid"}, format="json"
        )
        created, paid = AuditEntry.objects.order_by("id")

        log = self.client.get("/api/invoices/").json()[0]["status_log"]

        self.assertEqual(log["status"]["at"][:19], created.at.isoformat()[:19])
        self.assertEqual(log["payment"]["at"][:19], paid.at.isoformat()[:19])
        # There is no login yet, so nobody can be named
        self.assertEqual(log["payment"]["user"], "")

    def test_the_log_survives_a_backup_and_restore(self):
        self.make_duty_slip()
        before = list(AuditEntry.objects.values("action", "record_id", "at"))
        data = self.client.get("/api/backup/").json()

        res = self.client.post("/api/restore/", data, format="json")

        self.assertEqual(res.status_code, 200, res.data)
        after = list(AuditEntry.objects.values("action", "record_id", "at"))
        self.assertEqual(
            [(r["action"], r["record_id"]) for r in after],
            [(r["action"], r["record_id"]) for r in before],
        )
        # JSON keeps milliseconds, not microseconds
        self.assertLess(abs((after[0]["at"] - before[0]["at"]).total_seconds()), 0.01)
