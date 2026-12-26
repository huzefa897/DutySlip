"""Which rates apply: company rate over standard rate, stored rate over both."""

from api.models import CompanyCarRate


def get_car_rates(trip):
    try:
        override = CompanyCarRate.objects.get(company=trip.company, car=trip.car)
        base_rate = (
            override.base_rate if override.base_rate is not None else trip.car.base_rate
        )
        extra_km_rate = (
            override.extra_km_rate
            if override.extra_km_rate is not None
            else trip.car.extra_km_rate
        )
        extra_hr_rate = (
            override.extra_hr_rate
            if override.extra_hr_rate is not None
            else trip.car.extra_hr_rate
        )
        outstation_rate = (
            override.outstation_rate
            if override.outstation_rate is not None
            else trip.car.outstation_rate
        )
    except CompanyCarRate.DoesNotExist:
        base_rate = trip.car.base_rate
        extra_km_rate = trip.car.extra_km_rate
        extra_hr_rate = trip.car.extra_hr_rate
        outstation_rate = trip.car.outstation_rate

    return base_rate, extra_km_rate, extra_hr_rate, outstation_rate


def stored_or(stored, current):
    return current if stored is None else stored
