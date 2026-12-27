"""Duty slips as a PDF, two to an A4 page, laid out like the printed pad."""

from decimal import Decimal

from api.common.money import currency_symbol
from api.common.pdf import render_document


def _number(value):
    """100.00 as 100, and nothing for zero: a blank line to fill in by hand."""
    return f"{Decimal(value).normalize():f}" if value else ""


def _groups(slip, symbol):
    """The same fields and groups as the on-screen slip (DutySlipSheet.vue)."""

    def time(value):
        return value.strftime("%H:%M") if value else ""

    def amount(value):
        return f"{symbol}{value}" if value else ""

    vehicle = [
        [("Car", slip.car_name), ("Car No", ""), ("Driver's Name", "")],
    ]
    guest = [
        [("Name of the Guest", slip.guest_name), ("Company", slip.company_name)],
        [("Address", "")],
        [("Hotel", ""), ("Room No", ""), ("Tel. No", "")],
    ]
    journey = [
        [
            ("Starting Time", time(slip.start_time)),
            ("Closing Time", time(slip.end_time)),
            ("Waiting", ""),
        ],
        [
            ("Starting K.M", _number(slip.start_kms) or "0"),
            ("Closing K.M", _number(slip.end_kms) or "0"),
            ("Extra Kms", _number(slip.extra_kms)),
        ],
        [
            ("Total K.M", _number(slip.total_kms) or "0"),
            ("Extra Hrs", _number(slip.extra_hrs)),
            ("Driver Bhatta", amount(slip.driver_bhatta)),
        ],
    ]
    charges = [
        [("Parking", amount(slip.parking)), ("Amount", amount(slip.amount))],
        [("Notes", slip.notes or "")],
    ]
    return [vehicle, guest, journey, charges]


def duty_slips_document(duty_slips, business_of, base_url):
    """business_of(slip) is the business details that slip was created with."""
    slips = []
    for duty_slip in duty_slips:
        business = business_of(duty_slip)
        slips.append(
            {
                "record": duty_slip,
                "business": business,
                "words": (business.name if business else "").split(),
                "groups": _groups(duty_slip, currency_symbol(business)),
            }
        )
    pages = [slips[i : i + 2] for i in range(0, len(slips), 2)]
    return render_document("duty_slips.html", {"pages": pages}, base_url)
