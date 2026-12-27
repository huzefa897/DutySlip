"""Writing and reading the audit log."""

import re

from api.models import AuditEntry


def record_type(model):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", model.__name__).lower()


def record(action, instance):
    """Call in the same transaction as the change it describes."""
    AuditEntry.objects.create(
        action=action, record_type=record_type(type(instance)), record_id=instance.pk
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
