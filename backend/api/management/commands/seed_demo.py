from datetime import time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from api.models import (
    BusinessSettings,
    Car,
    Company,
    CompanyCarRate,
    DutySlip,
    Invoice,
    Party,
)
from api.billing.calculators import compute_trip
from api.duty_slips.services import compute_invoice_total

# Everything here is made up.
BUSINESS = {
    "name": "Demo Fleet Services (sample)",
    "abn": "DEMO-000",
    "address": "1 Example Street, Sampleton 0000",
    "phone": "000 000 000",
    "email": "accounts@demo-fleet.example",
}

# key: (abn, name)
COMPANIES = {
    "acme": ("DEMO-001", "Acme Example Pty Ltd"),
    "globex": ("DEMO-002", "Globex Sample Co"),
    "initech": ("DEMO-003", "Initech Placeholder Ltd"),
}

# key: (name, base, extra km, extra hr, outstation per km)
CARS = {
    "sedan": ("Demo Sedan", "300", "2.00", "20", "1.50"),
    "van": ("Demo Van", "450", "2.50", "25", "2.00"),
    "suv": ("Demo SUV", "600", "3.00", "30", "2.50"),
}

# (company, car): overrides; fields left out fall back to the car's own rate
RATES = {
    ("acme", "sedan"): {"base_rate": "275", "extra_km_rate": "1.75"},
    ("globex", "suv"): {"outstation_rate": "3.25"},
}

PARTIES = {
    "acme": ["Alex Sample", "Jordan Placeholder"],
    "globex": ["Sam Example"],
    "initech": ["Casey Testcase"],
}


def _regular(days_ago, car, km, start, end, bhatta="0", parking="0"):
    return ("regular", days_ago, car, km, start, end, bhatta, parking)


def _outstation(days_ago, car, km, bhatta="0", parking="0"):
    return ("outstation", days_ago, car, km, None, None, bhatta, parking)


# (company, party, invoice or None, trips). An invoice is (status, payment_status)
# and each company, party and trip type has at most one. Each trip has a unique
# key, stored in its notes so that later runs can recognise it.
BOOKINGS = [
    (
        "acme",
        "Alex Sample",
        ("finalised", "paid"),
        {
            "R01": _regular(40, "sedan", (1000, 1065), time(9), time(17)),
            "R02": _regular(
                38, "sedan", (1065, 1180), time(8), time(18, 30), parking="15"
            ),
        },
    ),
    (
        "globex",
        "Sam Example",
        ("finalised", "unpaid"),
        {
            "O01": _outstation(30, "suv", (5000, 5420), bhatta="50", parking="20"),
            "O02": _outstation(28, "suv", (5420, 5700), bhatta="50"),
        },
    ),
    (
        "initech",
        "Casey Testcase",
        ("draft", "unpaid"),
        {
            # Runs past midnight
            "R03": _regular(12, "van", (200, 290), time(18), time(3), bhatta="40"),
        },
    ),
    (
        "acme",
        "Jordan Placeholder",
        None,
        {
            "R04": _regular(5, "van", (300, 372), time(10), time(16)),
            "R05": _regular(3, "sedan", (1180, 1300), time(7), time(19), "40", "12.50"),
            "O03": _outstation(2, "sedan", (1300, 1650), bhatta="60"),
        },
    ),
    (
        "globex",
        "Sam Example",
        None,
        {"R06": _regular(1, "suv", (5700, 5760), time(9, 30), time(14))},
    ),
]


class Command(BaseCommand):
    help = (
        "Load fictional demo data. Safe to run again: it only adds what is missing "
        "and never changes or deletes existing records."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        self.created = 0

        if not BusinessSettings.objects.exists():
            BusinessSettings.objects.create(**BUSINESS)
            self.created += 1

        companies = {
            key: self._get_or_create(Company, {"abn": abn}, {"name": name})
            for key, (abn, name) in COMPANIES.items()
        }
        parties = {
            (key, name): self._get_or_create(
                Party, {"company": companies[key], "name": name}
            )
            for key, names in PARTIES.items()
            for name in names
        }
        cars = {}
        for key, (name, *rates) in CARS.items():
            fields = ("base_rate", "extra_km_rate", "extra_hr_rate", "outstation_rate")
            # Car names are not unique, so get_or_create could fail on duplicates
            cars[key] = Car.objects.filter(name=name).order_by("pk").first()
            if cars[key] is None:
                cars[key] = Car.objects.create(
                    name=name, **dict(zip(fields, map(Decimal, rates)))
                )
                self.created += 1
        for (company, car), overrides in RATES.items():
            self._get_or_create(
                CompanyCarRate,
                {"company": companies[company], "car": cars[car]},
                {field: Decimal(value) for field, value in overrides.items()},
            )

        for company, party, invoice, trips in BOOKINGS:
            self._book(
                companies[company], parties[company, party], cars, invoice, trips
            )

        self.stdout.write(
            self.style.SUCCESS(f"Demo data ready: {self.created} records added.")
        )

    def _get_or_create(self, model, lookup, defaults=None):
        obj, created = model.objects.get_or_create(**lookup, defaults=defaults)
        self.created += created
        return obj

    def _book(self, company, party, cars, invoice_spec, trips):
        missing = {
            key: spec
            for key, spec in trips.items()
            if not DutySlip.objects.filter(notes__contains=f"[demo:{key}]").exists()
        }

        # Only invoice a complete, new set of trips, so an existing invoice and
        # its total are left alone.
        invoice = None
        if invoice_spec and len(missing) == len(trips):
            trip_type = next(iter(trips.values()))[0]
            lookup = {"company": company, "party": party, "invoice_type": trip_type}
            if not Invoice.objects.filter(**lookup).exists():
                status, payment_status = invoice_spec
                invoice = Invoice.objects.create(
                    **lookup,
                    party_name=party.name,
                    status=status,
                    payment_status=payment_status,
                )
                self.created += 1

        today = timezone.localdate()
        for key, spec in missing.items():
            trip_type, days_ago, car, km, start, end, bhatta, parking = spec
            compute_trip(
                DutySlip(
                    invoice=invoice,
                    company=company,
                    party=party,
                    party_name=party.name,
                    trip_type=trip_type,
                    date=today - timedelta(days=days_ago),
                    car=cars[car],
                    start_kms=Decimal(km[0]),
                    end_kms=Decimal(km[1]),
                    start_time=start,
                    end_time=end,
                    driver_bhatta=Decimal(bhatta),
                    parking=Decimal(parking),
                    notes=f"Sample trip [demo:{key}]",
                )
            ).save()
            self.created += 1

        if invoice:
            compute_invoice_total(invoice)
