"""Writing and reading the audit log."""

import re
from decimal import Decimal

from api.models import AuditEntry

PRICE_FIELDS = ("base_rate", "extra_km_rate", "extra_hr_rate", "outstation_rate")


def prices(instance):
    """A car's or company rate's prices as text; all empty for no record."""
    values = {field: getattr(instance, field, None) for field in PRICE_FIELDS}
    return {
        field: None if value is None else f"{Decimal(value):.2f}"
        for field, value in values.items()
    }


def price_changes(before, after):
    """{field: [old, new]} for what differs between two results of prices()."""
    return {
        field: [before[field], after[field]]
        for field in PRICE_FIELDS
        if before[field] != after[field]
    }


def record_type(model):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", model.__name__).lower()


def record(action, instance, changes=None):
    """Call in the same transaction as the change it describes."""
    AuditEntry.objects.create(
        action=action,
        record_type=record_type(type(instance)),
        record_id=instance.pk,
        changes=changes or {},
    )


def latest_status_changes(invoice_ids):
    """{invoice id: {"status": entry, "payment": entry}}, in one query."""
    kinds = {
        "created": ("status", "payment"),
        "finalised": ("status",),
        "reopened": ("status",),
        "paid": ("payment",),
        "unpaid": ("payment",),
    }
    entries = AuditEntry.objects.filter(
        record_type="invoice", record_id__in=invoice_ids, action__in=kinds
    ).order_by("at", "id")
    changes = {}
    for entry in entries:
        for kind in kinds[entry.action]:
            changes.setdefault(entry.record_id, {})[kind] = {
                "user": entry.user_name,
                "at": entry.at,
            }
    return changes
