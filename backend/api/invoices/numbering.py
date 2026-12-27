"""The number printed on an invoice: the business's prefix and a running serial."""

from django.apps import apps
from django.db.models import Max


def next_number():
    """(serial, number) for a new invoice. Call inside a transaction."""
    settings_model = apps.get_model("api", "BusinessSettings")
    # The lock makes two invoices created at once take turns
    settings = settings_model.objects.select_for_update().first()
    prefix = (
        settings.invoice_prefix
        if settings
        else settings_model._meta.get_field("invoice_prefix").default
    )
    serial = highest_serial() + 1
    return serial, f"{prefix}{serial:03}"


def highest_serial():
    invoices = apps.get_model("api", "Invoice").all_objects
    mark = apps.get_model("api", "SerialMark").objects.filter(pk=1).first()
    return max(
        invoices.aggregate(Max("serial"))["serial__max"] or 0,
        mark.highest if mark else 0,
    )


def remember_serials():
    """Call before invoices are removed, so their serials are not given again."""
    apps.get_model("api", "SerialMark").objects.update_or_create(
        pk=1, defaults={"highest": highest_serial()}
    )


def number_before_prefixes(invoice_id, year):
    """What an invoice issued before numbers were stored showed."""
    return f"786/110/{year}{invoice_id:03}"
