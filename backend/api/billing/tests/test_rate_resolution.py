"""Effective rates: company rate over standard rate, field by field."""

from api.common.testing import Base
from api.models import CompanyRate, DutySlip
from api.billing.rates import resolve_effective_rates


class EffectiveRateTests(Base):
    def rates(self, company=None):
        duty_slip = DutySlip(company=company or self.company, car=self.car)
        return resolve_effective_rates(duty_slip)

    def company_rate(self, **fields):
        CompanyRate.objects.create(company=self.company, car=self.car, **fields)

    def test_standard_rates_apply_without_a_company_rate(self):
        self.assertEqual(self.rates(), (100, 2, 3, 5))

    def test_a_full_company_rate_replaces_every_field(self):
        self.company_rate(
            base_rate=85, extra_km_rate=1, extra_hr_rate=20, outstation_rate=7
        )
        self.assertEqual(self.rates(), (85, 1, 20, 7))

    def test_each_empty_field_falls_back_on_its_own(self):
        self.company_rate(base_rate=85, extra_hr_rate=20)
        self.assertEqual(self.rates(), (85, 2, 20, 5))

    def test_zero_is_a_company_rate_not_a_missing_one(self):
        self.company_rate(
            base_rate=0, extra_km_rate=0, extra_hr_rate=0, outstation_rate=0
        )
        self.assertEqual(self.rates(), (0, 0, 0, 0))

    def test_another_company_keeps_the_standard_rates(self):
        self.company_rate(base_rate=85)
        self.assertEqual(self.rates(self.other), (100, 2, 3, 5))
