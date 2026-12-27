from api.common.testing import Base
from api.models import CompanyRate


class CompanyRatePricingTests(Base):
    def test_outstation_override_is_saved_and_used(self):
        self.client.post(
            f"/api/companies/{self.company.id}/rates/",
            {"car": self.car.id, "outstation_rate": 9},
            format="json",
        )
        self.assertEqual(CompanyRate.objects.get().outstation_rate, 9)
        self.assertEqual(self.make_duty_slip(duty_type="outstation").amount, 900)

    def test_company_rate_input_is_checked(self):
        url = f"/api/companies/{self.company.id}/rates/"
        for data in (
            {"car": self.car.id, "base_rate": "abc"},
            {"car": self.car.id, "base_rate": "123456789012"},
            {"car": self.car.id, "extra_km_rate": "1.005"},
            {"car": 999999, "base_rate": 1},
            {"car": "abc"},
            {"base_rate": 1},
        ):
            response = self.client.post(url, data, format="json")
            self.assertEqual(response.status_code, 400, data)
        self.assertFalse(CompanyRate.objects.exists())

    def test_blank_company_rates_are_left_empty(self):
        url = f"/api/companies/{self.company.id}/rates/"
        data = {"car": self.car.id, "base_rate": "", "extra_km_rate": "null"}
        self.assertEqual(self.client.post(url, data, format="json").status_code, 201)
        rate = CompanyRate.objects.get()
        self.assertIsNone(rate.base_rate)
        self.assertIsNone(rate.extra_km_rate)
