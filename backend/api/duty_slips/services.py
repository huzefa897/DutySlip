"""The one place duty slips are changed, and their invoices re-totalled."""

from decimal import Decimal

from django.db import transaction

from api.billing.calculators import compute_duty_slip
from api.models import DutySlip, Invoice


@transaction.atomic
def compute_invoice_total(invoice):
    # Totals of one invoice take turns, so each sees the other's saved slips.
    # no_key: slips pointing at the invoice don't count as competing for it.
    Invoice.objects.select_for_update(no_key=True).get(pk=invoice.pk)
    duty_slips = DutySlip.objects.filter(invoice=invoice)
    total = sum((t.amount for t in duty_slips), Decimal("0"))
    invoice.total = total
    # Only the total, so a status changed meanwhile is not overwritten
    invoice.save(update_fields=["total"])
    return invoice


def create_duty_slip(serializer):
    duty_slip = serializer.save()
    if duty_slip.guest:
        duty_slip.guest_name = duty_slip.guest.name
    duty_slip = compute_duty_slip(duty_slip)
    duty_slip.save()
    if duty_slip.invoice:
        compute_invoice_total(duty_slip.invoice)
    return duty_slip


def update_duty_slip(serializer):
    """Save a validated change to an existing duty slip."""
    duty_slip = serializer.instance
    old_invoice = duty_slip.invoice
    old_pricing = (duty_slip.car_id, duty_slip.company_id)

    duty_slip = serializer.save()
    if duty_slip.guest:
        duty_slip.guest_name = duty_slip.guest.name
    if (duty_slip.car_id, duty_slip.company_id) != old_pricing:
        # A different car or company means different rates
        duty_slip.base_rate = duty_slip.extra_km_rate = duty_slip.extra_hr_rate = None
        duty_slip.outstation_rate = 0
    duty_slip = compute_duty_slip(duty_slip)
    duty_slip.save()
    if old_invoice and old_invoice != duty_slip.invoice:
        compute_invoice_total(old_invoice)
    if duty_slip.invoice:
        compute_invoice_total(duty_slip.invoice)
    return duty_slip


def delete_duty_slip(duty_slip):
    invoice = duty_slip.invoice
    duty_slip.delete()
    if invoice:
        compute_invoice_total(invoice)
