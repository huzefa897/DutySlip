"""The one place duty slips are changed, and their invoices re-totalled."""

from decimal import Decimal

from django.db import transaction

from api.billing.calculators import compute_trip
from api.models import DutySlip, Invoice


@transaction.atomic
def compute_invoice_total(invoice):
    # Totals of one invoice take turns, so each sees the other's saved slips.
    # no_key: slips pointing at the invoice don't count as competing for it.
    Invoice.objects.select_for_update(no_key=True).get(pk=invoice.pk)
    trips = DutySlip.objects.filter(invoice=invoice)
    grand_total = sum((t.row_total for t in trips), Decimal("0"))
    invoice.grand_total = grand_total
    # Only the total, so a status changed meanwhile is not overwritten
    invoice.save(update_fields=["grand_total"])
    return invoice


def create_duty_slip(serializer):
    trip = serializer.save()
    if trip.party:
        trip.party_name = trip.party.name
    trip = compute_trip(trip)
    trip.save()
    if trip.invoice:
        compute_invoice_total(trip.invoice)
    return trip


def update_duty_slip(serializer):
    """Save a validated change to an existing duty slip."""
    trip = serializer.instance
    old_invoice = trip.invoice
    old_pricing = (trip.car_id, trip.company_id)

    trip = serializer.save()
    if trip.party:
        trip.party_name = trip.party.name
    if (trip.car_id, trip.company_id) != old_pricing:
        # A different car or company means different rates
        trip.base_rate = trip.extra_km_rate = trip.extra_hr_rate = None
        trip.outstation_rate = 0
    trip = compute_trip(trip)
    trip.save()
    if old_invoice and old_invoice != trip.invoice:
        compute_invoice_total(old_invoice)
    if trip.invoice:
        compute_invoice_total(trip.invoice)
    return trip


def delete_duty_slip(trip):
    invoice = trip.invoice
    trip.delete()
    if invoice:
        compute_invoice_total(invoice)
