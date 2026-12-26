"""Which rates apply: company rate over standard rate, stored rate over both."""

from api.models import CompanyRate


def resolve_effective_rates(duty_slip):
    try:
        override = CompanyRate.objects.get(company=duty_slip.company, car=duty_slip.car)
        base_rate = (
            override.base_rate
            if override.base_rate is not None
            else duty_slip.car.base_rate
        )
        extra_km_rate = (
            override.extra_km_rate
            if override.extra_km_rate is not None
            else duty_slip.car.extra_km_rate
        )
        extra_hr_rate = (
            override.extra_hr_rate
            if override.extra_hr_rate is not None
            else duty_slip.car.extra_hr_rate
        )
        outstation_rate = (
            override.outstation_rate
            if override.outstation_rate is not None
            else duty_slip.car.outstation_rate
        )
    except CompanyRate.DoesNotExist:
        base_rate = duty_slip.car.base_rate
        extra_km_rate = duty_slip.car.extra_km_rate
        extra_hr_rate = duty_slip.car.extra_hr_rate
        outstation_rate = duty_slip.car.outstation_rate

    return base_rate, extra_km_rate, extra_hr_rate, outstation_rate


def stored_or(stored, current):
    return current if stored is None else stored
