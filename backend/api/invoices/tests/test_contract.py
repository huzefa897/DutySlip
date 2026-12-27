"""Response fields the frontend relies on."""

from api.common.testing import Base
from api.models import Invoice

FIELDS = {
    "id",
    "company",
    "company_name",
    "guest",
    "guest_name",
    "duty_type",
    "status",
    "payment_status",
    "total",
    "created_at",
    "duty_slips",
}


class InvoiceContractTests(Base):
    def test_create_list_detail_and_status_changes(self):
        created = self.client.post(
            "/api/invoices/",
            {"company": self.company.id, "guest": self.guest.id},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertEqual(set(created.data), FIELDS)
        self.assertEqual(created.data["guest_name"], "Guest")
        url = f"/api/invoices/{created.data['id']}/"
        self.assertEqual(set(self.client.get("/api/invoices/").data[0]), FIELDS)
        self.assertEqual(set(self.client.get(url).data), FIELDS)
        self.assertEqual(
            set(self.client.get(url + "edit/").data["invoice"]), FIELDS - {"duty_slips"}
        )

        paid = self.client.patch(
            url + "payment-status/", {"payment_status": "paid"}, format="json"
        ).data
        self.assertEqual((paid["status"], paid["payment_status"]), ("draft", "paid"))
        done = self.client.patch(
            url + "status/", {"status": "finalised"}, format="json"
        ).data
        self.assertEqual(
            (done["status"], done["payment_status"]), ("finalised", "paid")
        )

        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Invoice.objects.exists())
