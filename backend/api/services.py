from decimal import Decimal

from .models import DutySlip, Invoice


def compute_invoice_total(invoice: Invoice) -> Invoice:
    trips = DutySlip.objects.filter(invoice=invoice)
    grand_total = sum((t.row_total for t in trips), Decimal("0"))
    invoice.grand_total = grand_total
    invoice.save()
    return invoice
