"""Charges for a duty slip."""

from datetime import datetime, timedelta
from decimal import Decimal

from api.models import DutySlip

from .rates import resolve_effective_rates, stored_or

KM_THRESHOLD = Decimal("80")
HR_THRESHOLD = Decimal("8")


def compute_duty_slip(duty_slip: DutySlip) -> DutySlip:
    if duty_slip.duty_type == "outstation":
        return compute_outstation_duty_slip(duty_slip)
    return compute_regular_duty_slip(duty_slip)


def compute_regular_duty_slip(duty_slip: DutySlip) -> DutySlip:
    base_rate, extra_km_rate, extra_hr_rate, _ = resolve_effective_rates(duty_slip)
    # A slip keeps the rates it was first priced at
    base_rate = duty_slip.base_rate = stored_or(duty_slip.base_rate, base_rate)
    extra_km_rate = duty_slip.extra_km_rate = stored_or(
        duty_slip.extra_km_rate, extra_km_rate
    )
    extra_hr_rate = duty_slip.extra_hr_rate = stored_or(
        duty_slip.extra_hr_rate, extra_hr_rate
    )

    # KMs
    total_kms = duty_slip.end_kms - duty_slip.start_kms
    extra_kms = max(Decimal("0"), total_kms - KM_THRESHOLD)
    extra_kms_amount = extra_kms * extra_km_rate

    # Hours
    start_dt = datetime.combine(duty_slip.date, duty_slip.start_time)
    end_dt = datetime.combine(duty_slip.date, duty_slip.end_time)
    if end_dt < start_dt:
        end_dt += timedelta(days=1)

    total_hrs = Decimal(str((end_dt - start_dt).total_seconds() / 3600))
    extra_hrs = max(Decimal("0"), total_hrs - HR_THRESHOLD)
    extra_hrs_amount = extra_hrs * extra_hr_rate

    amount = (
        base_rate
        + extra_kms_amount
        + extra_hrs_amount
        + duty_slip.driver_bhatta
        + duty_slip.parking
    )

    duty_slip.total_kms = total_kms
    duty_slip.extra_kms = extra_kms
    duty_slip.extra_kms_amount = extra_kms_amount
    duty_slip.extra_hrs = extra_hrs
    duty_slip.extra_hrs_amount = extra_hrs_amount
    duty_slip.amount = amount

    return duty_slip


def compute_outstation_duty_slip(duty_slip: DutySlip) -> DutySlip:
    # A slip already priced keeps its rate, even a rate of 0
    priced = getattr(duty_slip, "keeps_outstation_rate", False)
    if duty_slip.outstation_rate or priced:
        outstation_rate = duty_slip.outstation_rate
    else:
        outstation_rate = resolve_effective_rates(duty_slip)[3]

    total_kms = duty_slip.end_kms - duty_slip.start_kms
    km_cost = total_kms * outstation_rate

    amount = km_cost + duty_slip.driver_bhatta + duty_slip.parking

    duty_slip.total_kms = total_kms
    duty_slip.outstation_rate = outstation_rate
    duty_slip.extra_kms = Decimal("0")
    duty_slip.extra_kms_amount = Decimal("0")
    duty_slip.extra_hrs = Decimal("0")
    duty_slip.extra_hrs_amount = Decimal("0")
    duty_slip.amount = amount

    return duty_slip


def shown_rate(duty_slip):
    """The rate an invoice lists for a duty slip: the one it was priced at."""
    if duty_slip.duty_type == "outstation":
        return duty_slip.outstation_rate
    if duty_slip.base_rate is not None:
        return duty_slip.base_rate
    return resolve_effective_rates(duty_slip)[0]


def display_hours(duty_slip):
    """Return total duty slip hours for regular duty slips; 0 for outstation."""
    if not duty_slip.start_time or not duty_slip.end_time:
        return Decimal("0")
    s = datetime.combine(duty_slip.date, duty_slip.start_time)
    e = datetime.combine(duty_slip.date, duty_slip.end_time)
    if e < s:
        e += timedelta(days=1)
    return Decimal(str(round((e - s).total_seconds() / 3600, 2)))
