"""The reference number printed on an invoice."""


def invoice_reference(invoice):
    """The year is the invoice's own, so the reference never changes."""
    return f"786/110/{invoice.created_at.year}{str(invoice.id).zfill(3)}"
