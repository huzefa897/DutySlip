"""The number printed on an invoice: the business's prefix and a running serial."""

from django.apps import apps
from django.db.models import Max


def next_number():
    """(serial, number) for a new invoice. Call inside a transaction."""
    settings_model = apps.get_model("api", "BusinessSettings")
    invoice_model = apps.get_model("api", "Invoice")
    # The lock makes two invoices created at once take turns
    settings = settings_model.objects.select_for_update().first()
    prefix = (
        settings.invoice_prefix
        if settings
        else settings_model._meta.get_field("invoice_prefix").default
    )
    serial = (
        invoice_model.all_objects.aggregate(Max("serial"))["serial__max"] or 0
    ) + 1
    return serial, f"{prefix}{serial:03}"


def number_before_prefixes(invoice_id, year):
    """What an invoice issued before numbers were stored showed."""
    return f"786/110/{year}{invoice_id:03}"
