"""Build a JSON backup of the business data."""

import datetime
import json

from django.core.serializers.json import DjangoJSONEncoder

from api.models import (
    BusinessSettings,
    Car,
    Company,
    CompanyCarRate,
    DutySlip,
    Invoice,
    Party,
)


def get_backup_data():
    settings_rows = list(BusinessSettings.objects.values())
    for row in settings_rows:
        row.pop("github_token", None)  # never write the secret into a backup

    data = {
        "version": "1.0",
        "exported_at": datetime.datetime.now(),
        "companies": list(Company.objects.values()),
        "parties": list(Party.objects.values()),
        "cars": list(Car.objects.values()),
        "company_car_rates": list(CompanyCarRate.objects.values()),
        "invoices": list(Invoice.objects.values()),
        "trips": list(DutySlip.objects.values()),
        "business_settings": settings_rows,
    }
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))
