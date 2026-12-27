"""Charges for a duty slip."""

from datetime import datetime, timedelta
from decimal import Decimal

from api.models import DutySlip

from .rates import get_car_rates, stored_or

KM_THRESHOLD = Decimal("80")
HR_THRESHOLD = Decimal("8")


def compute_trip(trip: DutySlip) -> DutySlip:
    if trip.trip_type == "outstation":
        return compute_outstation_trip(trip)
    return compute_regular_trip(trip)


def compute_regular_trip(trip: DutySlip) -> DutySlip:
    base_rate, extra_km_rate, extra_hr_rate, _ = get_car_rates(trip)
    # A slip keeps the rates it was first priced at
    base_rate = trip.base_rate = stored_or(trip.base_rate, base_rate)
    extra_km_rate = trip.extra_km_rate = stored_or(trip.extra_km_rate, extra_km_rate)
    extra_hr_rate = trip.extra_hr_rate = stored_or(trip.extra_hr_rate, extra_hr_rate)

    # KMs
    total_kms = trip.end_kms - trip.start_kms
    extra_kms = max(Decimal("0"), total_kms - KM_THRESHOLD)
    extra_kms_amount = extra_kms * extra_km_rate

    # Hours
    start_dt = datetime.combine(trip.date, trip.start_time)
    end_dt = datetime.combine(trip.date, trip.end_time)
    if end_dt < start_dt:
        end_dt += timedelta(days=1)

    total_hrs = Decimal(str((end_dt - start_dt).total_seconds() / 3600))
    extra_hrs = max(Decimal("0"), total_hrs - HR_THRESHOLD)
    extra_hrs_amount = extra_hrs * extra_hr_rate

    row_total = (
        base_rate
        + extra_kms_amount
        + extra_hrs_amount
        + trip.driver_bhatta
        + trip.parking
    )

    trip.total_kms = total_kms
    trip.extra_kms = extra_kms
    trip.extra_kms_amount = extra_kms_amount
    trip.extra_hrs = extra_hrs
    trip.extra_hrs_amount = extra_hrs_amount
    trip.row_total = row_total

    return trip


def compute_outstation_trip(trip: DutySlip) -> DutySlip:
    outstation_rate = trip.outstation_rate or get_car_rates(trip)[3]

    total_kms = trip.end_kms - trip.start_kms
    km_cost = total_kms * outstation_rate

    row_total = km_cost + trip.driver_bhatta + trip.parking

    trip.total_kms = total_kms
    trip.outstation_rate = outstation_rate
    trip.extra_kms = Decimal("0")
    trip.extra_kms_amount = Decimal("0")
    trip.extra_hrs = Decimal("0")
    trip.extra_hrs_amount = Decimal("0")
    trip.row_total = row_total

    return trip


def display_hours(trip):
    """Return total trip hours for regular trips; 0 for outstation."""
    if not trip.start_time or not trip.end_time:
        return Decimal("0")
    s = datetime.combine(trip.date, trip.start_time)
    e = datetime.combine(trip.date, trip.end_time)
    if e < s:
        e += timedelta(days=1)
    return Decimal(str(round((e - s).total_seconds() / 3600, 2)))
