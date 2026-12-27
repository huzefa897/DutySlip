"""Response fields the frontend relies on."""

from api.common.testing import Base

FIELDS = {
    "id",
    "invoice",
    "invoice_created_at",
    "invoice_number",
    "company",
    "company_name",
    "guest",
    "guest_name",
    "duty_type",
    "date",
    "car",
    "car_name",
    "start_kms",
    "end_kms",
    "total_kms",
    "extra_kms",
    "extra_kms_amount",
    "start_time",
    "end_time",
    "extra_hrs",
    "extra_hrs_amount",
    "base_rate",
    "extra_km_rate",
    "extra_hr_rate",
    "outstation_rate",
    "driver_bhatta",
    "parking",
    "amount",
    "notes",
}


class DutySlipContractTests(Base):
    def test_list_and_detail_fields(self):
        duty_slip = self.make_duty_slip()
        (listed,) = self.client.get("/api/duty-slips/").data
        self.assertEqual(set(listed), FIELDS)
        self.assertEqual(
            set(self.client.get(f"/api/duty-slips/{duty_slip.id}/").data),
            FIELDS | {"business_details"},
        )
        self.assertEqual(listed["amount"], "140.00")

    def test_a_duplicate_is_unassigned_and_priced_at_current_rates(self):
        duty_slip = self.make_duty_slip()
        self.client.post(
            f"/api/companies/{self.company.id}/rates/",
            {"car": self.car.id, "base_rate": 200},
            format="json",
        )
        response = self.client.post(f"/api/duty-slips/{duty_slip.id}/duplicate/")
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data["invoice"])
        self.assertEqual(response.data["amount"], "240.00")

    def test_missing_duty_slip(self):
        response = self.client.get("/api/duty-slips/999/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data, {"error": "Duty slip not found"})
