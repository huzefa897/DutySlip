"""Charges for regular and outstation duty slips, as saved to the database."""

from decimal import Decimal

from api.common.testing import Base


class RegularDutyTests(Base):
    def assert_charges(self, duty_slip, **expected):
        for field, value in expected.items():
            self.assertEqual(getattr(duty_slip, field), Decimal(value), field)

    def test_exactly_80_km_and_8_hours_cost_the_base_rate(self):
        self.assert_charges(
            self.make_duty_slip(end_kms=80),
            extra_kms="0",
            extra_hrs="0",
            amount="100",
        )

    def test_distance_over_80_km_is_charged(self):
        self.assert_charges(
            self.make_duty_slip(end_kms=81),
            extra_kms="1",
            extra_kms_amount="2",
            amount="102",
        )

    def test_time_over_8_hours_is_priced_before_rounding(self):
        # 20 minutes over: 0.333... h x 3 is 1.00, not 0.33 x 3
        self.assert_charges(
            self.make_duty_slip(end_kms=80, end_time="17:20"),
            extra_hrs="0.33",
            extra_hrs_amount="1.00",
            amount="101.00",
        )

    def test_an_end_time_before_the_start_is_the_next_day(self):
        self.assert_charges(
            self.make_duty_slip(end_kms=80, start_time="22:00", end_time="08:00"),
            extra_hrs="2",
            amount="106",
        )

    def test_driver_bhatta_and_parking_are_added(self):
        self.assert_charges(
            self.make_duty_slip(end_kms=80, driver_bhatta=10, parking=5),
            amount="115",
        )


class OutstationDutyTests(Base):
    def test_every_km_is_charged_with_no_base_or_time_charge(self):
        duty_slip = self.make_duty_slip(
            duty_type="outstation",
            start_time=None,
            end_time=None,
            driver_bhatta=10,
            parking=5,
        )
        self.assertEqual(duty_slip.amount, 515)
        self.assertEqual(duty_slip.extra_kms, 0)
        self.assertEqual(duty_slip.extra_hrs, 0)
        self.assertIsNone(duty_slip.base_rate)
