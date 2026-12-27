"""The one place duty slips are changed, and their invoices re-totalled."""

from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import ValidationError

from api.audit.log import record
from api.billing.calculators import compute_duty_slip
from api.models import DutySlip, Invoice

from .rules import is_finalised

LOCKED = "This invoice is finalised. Set it to draft first."
DELETED = "This invoice has been deleted."


def lock_invoices(*invoices):
    """Hold these invoices until the transaction ends, and read them afresh.

    Changes to an invoice or its duty slips take turns on this lock. It is taken
    in id order, so two changes can't each wait for the other. Invoices are
    locked before duty slips.
    """
    ids = {i.pk for i in invoices if i}
    # no_key: slips pointing at an invoice don't count as competing for it
    rows = Invoice.all_objects.select_for_update(no_key=True)
    return {row.pk: row for row in rows.filter(pk__in=ids).order_by("pk")}


def check_unlocked(*invoices):
    """A finalised invoice and its duty slips can't change until it is reopened."""
    for invoice in lock_invoices(*invoices).values():
        if invoice.deleted_at:
            raise ValidationError({"error": DELETED})
        if is_finalised(invoice):
            raise ValidationError({"error": LOCKED})


@transaction.atomic
def compute_invoice_total(invoice):
    # Totals of one invoice take turns, so each sees the other's saved slips.
    # no_key: slips pointing at the invoice don't count as competing for it.
    lock_invoices(invoice)
    duty_slips = DutySlip.objects.filter(invoice=invoice)
    total = sum((t.amount for t in duty_slips), Decimal("0"))
    invoice.total = total
    # Only the total, so a status changed meanwhile is not overwritten
    invoice.save(update_fields=["total"])
    return invoice


@transaction.atomic
def create_duty_slip(serializer):
    check_unlocked(serializer.validated_data.get("invoice"))
    duty_slip = serializer.save()
    if duty_slip.guest:
        duty_slip.guest_name = duty_slip.guest.name
    duty_slip = compute_duty_slip(duty_slip)
    duty_slip.save()
    if duty_slip.invoice:
        compute_invoice_total(duty_slip.invoice)
    record("created", duty_slip)
    return duty_slip


@transaction.atomic
def update_duty_slip(serializer):
    """Save a validated change to an existing duty slip."""
    duty_slip = serializer.instance
    old_invoice = duty_slip.invoice
    check_unlocked(old_invoice, serializer.validated_data.get("invoice"))
    old_pricing = (duty_slip.car_id, duty_slip.company_id)
    old_car, old_company = old_pricing
    was_outstation = duty_slip.duty_type == "outstation"

    duty_slip = serializer.save()
    if duty_slip.guest:
        duty_slip.guest_name = duty_slip.guest.name
    # A newly picked car or company brings its current name
    if duty_slip.car_id != old_car:
        duty_slip.car_name = ""
    if duty_slip.company_id != old_company:
        duty_slip.company_name = ""
    if (duty_slip.car_id, duty_slip.company_id) != old_pricing:
        # A different car or company means different rates
        duty_slip.base_rate = duty_slip.extra_km_rate = duty_slip.extra_hr_rate = None
        duty_slip.outstation_rate = 0
    elif was_outstation:
        duty_slip.keeps_outstation_rate = True
    duty_slip = compute_duty_slip(duty_slip)
    duty_slip.save()
    if old_invoice and old_invoice != duty_slip.invoice:
        compute_invoice_total(old_invoice)
    if duty_slip.invoice:
        compute_invoice_total(duty_slip.invoice)
    record("updated", duty_slip)
    return duty_slip


@transaction.atomic
def delete_duty_slip(duty_slip):
    invoice = duty_slip.invoice
    check_unlocked(invoice)
    duty_slip.soft_delete()
    record("deleted", duty_slip)
    if invoice:
        compute_invoice_total(invoice)
