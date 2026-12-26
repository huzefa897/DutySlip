"""Render an invoice as a PDF document."""

import datetime

from api.billing.calculators import display_hours
from api.common.money import currency_symbol
from api.common.pdf import render_document


def invoice_document(invoice, business, base_url):
    duty_slips = list(invoice.duty_slips.order_by("date"))
    for duty_slip in duty_slips:
        duty_slip.total_hrs = display_hours(duty_slip)
    return render_document(
        "invoice.html",
        {
            "invoice": invoice,
            "duty_slips": duty_slips,
            "settings": business,
            "currency": currency_symbol(business),
            "invoice_ref": invoice.number,
            "logo_url": business.logo if business and business.logo else "",
            "today": datetime.date.today().strftime("%d %B %Y"),
        },
        base_url,
    )
