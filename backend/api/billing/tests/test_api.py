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
