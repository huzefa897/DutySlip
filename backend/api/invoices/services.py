"""Every change to an invoice. Each locks it first; see lock_invoices."""

from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from api.audit.log import record
from api.duty_slips import rules
from api.duty_slips.services import (
    check_unlocked,
    compute_invoice_total,
    lock_invoices,
)
from api.models import DutySlip, Invoice


def _locked(invoice):
    """The invoice as it is now, held until the transaction ends."""
    current = lock_invoices(invoice)[invoice.pk]
    if current.deleted_at:
        raise NotFound({"error": "Not found"})
    return current


@transaction.atomic
def create_invoice(serializer):
    invoice = serializer.save()
    if invoice.guest:
        invoice.guest_name = invoice.guest.name
        invoice.save(update_fields=["guest_name"])
    record("created", invoice)
    return invoice


@transaction.atomic
def delete_invoice(invoice):
    """A deleted invoice keeps its number; its duty slips become unassigned."""
    check_unlocked(invoice)
    invoice = _locked(invoice)
    invoice.duty_slips.update(invoice=None)
    invoice.soft_delete()
    record("deleted", invoice)


@transaction.atomic
def assign_duty_slips(invoice, duty_slip_ids):
    duty_slips = DutySlip.objects.filter(id__in=duty_slip_ids)
    previous = list(
        Invoice.objects.filter(duty_slips__in=duty_slips)
        .exclude(pk=invoice.pk)
        .distinct()
    )
    locked = lock_invoices(invoice, *previous)
    invoice = _locked(invoice)
    check_unlocked(invoice)

    # Read again now that they are held: one may have moved while we waited
    held = list(duty_slips.select_for_update().order_by("pk"))
    if any(slip.invoice_id and slip.invoice_id not in locked for slip in held):
        raise ValidationError(
            {"error": "A selected duty slip was just changed. Try again."}
        )
    if not all(rules.same_company(invoice, slip.company_id) for slip in held):
        raise ValidationError(
            {"error": "Selected duty slips must belong to the invoice's company."}
        )
    if any(
        rules.is_finalised(locked[slip.invoice_id])
        for slip in held
        if slip.invoice_id and slip.invoice_id != invoice.pk
    ):
        raise ValidationError(
            {"error": "A selected duty slip is already on a finalised invoice."}
        )
    if not all(rules.same_duty_type(invoice, slip.duty_type) for slip in held):
        raise ValidationError(
            {"error": "Selected duty slips must match the invoice duty type."}
        )

    moving = [slip for slip in held if slip.invoice_id != invoice.pk]
    duty_slips.update(invoice=invoice)
    for other in previous:
        compute_invoice_total(other)
    compute_invoice_total(invoice)
    for slip in moving:
        slip.invoice = invoice
        record("assigned", slip)
    return invoice


@transaction.atomic
def remove_duty_slip(invoice, duty_slip_id):
    check_unlocked(invoice)
    invoice = _locked(invoice)
    try:
        duty_slip = DutySlip.objects.select_for_update().get(
            pk=duty_slip_id, invoice=invoice
        )
    except DutySlip.DoesNotExist:
        raise NotFound({"error": "Not found"}) from None
    duty_slip.invoice = None
    duty_slip.save()
    compute_invoice_total(invoice)
    record("removed", duty_slip)
    return invoice


def _change(invoice, field, value, action):
    invoice = _locked(invoice)
    if getattr(invoice, field) != value:
        setattr(invoice, field, value)
        # Only this field, so nothing else saved meanwhile is overwritten
        invoice.save(update_fields=[field])
        record(action, invoice)
    return invoice


@transaction.atomic
def set_status(invoice, status):
    if status not in ("draft", "finalised"):
        raise ValidationError({"error": "Invalid status"})
    action = "finalised" if status == "finalised" else "reopened"
    return _change(invoice, "status", status, action)


@transaction.atomic
def set_payment_status(invoice, payment_status):
    if payment_status not in ("unpaid", "paid"):
        raise ValidationError({"error": "Invalid payment status"})
    return _change(invoice, "payment_status", payment_status, payment_status)
