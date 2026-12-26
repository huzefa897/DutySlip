"""Build a JSON backup of the business data."""

import datetime
import json

from django.core.serializers.json import DjangoJSONEncoder

from api.models import (
    AuditEntry,
    BusinessSettings,
    BusinessSnapshot,
    Car,
    Company,
    CompanyRate,
    DutySlip,
    DutySlipDraft,
    Invoice,
    Guest,
)


def get_backup_data():
    settings_rows = list(BusinessSettings.objects.values())
    for row in settings_rows:
        row.pop("github_token", None)  # never write the secret into a backup

    data = {
        "version": "2.0",
        "exported_at": datetime.datetime.now(),
        "companies": list(Company.all_objects.values()),
        "guests": list(Guest.all_objects.values()),
        "cars": list(Car.all_objects.values()),
        "company_rates": list(CompanyRate.all_objects.values()),
        "audit_entries": list(AuditEntry.objects.order_by("id").values()),
        "business_snapshots": list(BusinessSnapshot.objects.values()),
        "invoices": list(Invoice.all_objects.values()),
        "duty_slips": list(DutySlip.all_objects.values()),
        "duty_slip_drafts": list(DutySlipDraft.all_objects.values()),
        "business_settings": settings_rows,
    }
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))
