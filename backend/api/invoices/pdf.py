"""Render an invoice as a PDF document."""

from api.billing.calculators import display_hours
from api.common.money import currency_symbol
from api.common.pdf import render_document


def _hours(duty_slip):
    """As the screen shows them: 8, 8.33, or a dash without both times."""
    if not duty_slip.start_time or not duty_slip.end_time:
        return "-"
    return f"{display_hours(duty_slip).normalize():f}"


def invoice_document(invoice, business, base_url):
    duty_slips = list(invoice.duty_slips.order_by("date"))
    for duty_slip in duty_slips:
        duty_slip.total_hrs = _hours(duty_slip)
    return render_document(
        "invoice.html",
        {
            "invoice": invoice,
            "duty_slips": duty_slips,
            "settings": business,
            "currency": currency_symbol(business),
            "words": (business.name if business else "").split(),
            "logo_url": business.logo if business and business.logo else "",
        },
        base_url,
    )
