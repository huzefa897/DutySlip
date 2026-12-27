"""Translate backups written under earlier names into the current format.

This is the only place outside migrations that knows the old names. Version 1.0
used "party" for guest, "trip" for duty slip, and "trip_type" and
"invoice_type" for duty type, "row_total" for amount, "grand_total" for total
and "company car rate" for company rate.
"""

from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from api.billing.calculators import HR_THRESHOLD

SECTIONS = {
    "parties": "guests",
    "trips": "duty_slips",
    "company_car_rates": "company_rates",
}
FIELDS = {
    "party_id": "guest_id",
    "party_name": "guest_name",
    "trip_type": "duty_type",
    "invoice_type": "duty_type",
    "row_total": "amount",
    "grand_total": "total",
}
CENT = Decimal("0.01")


def upgrade(backup):
    """A version 1.0 backup as the current format. The input is not changed."""
    data = {SECTIONS.get(key, key): value for key, value in backup.items()}
    for key, rows in data.items():
        if isinstance(rows, list):
            data[key] = [
                {FIELDS.get(name, name): value for name, value in row.items()}
                for row in rows
            ]
    if "parties" not in backup:
        _rebuild_guests(data)
    _recover_rates(data.get("duty_slips", []))
    return {**data, "version": "2.0"}


def _rebuild_guests(data):
    """Backups made before guests were saved: rebuild them from the names."""
    ids = {}  # old guest id -> rebuilt id
    by_name = {}  # (company id, name) -> rebuilt id
    # Duty slips come first: they have the more reliable names
    rows = [*data.get("duty_slips", []), *data.get("invoices", [])]
    for row in rows:
        old_id, name = row.get("guest_id"), row.get("guest_name")
        if old_id is not None and old_id not in ids and name:
            ids[old_id] = by_name.setdefault((row["company_id"], name), old_id)
    for row in rows:
        if row.get("guest_id") is not None:
            row["guest_id"] = ids.get(row["guest_id"])
    data["guests"] = [
        {"id": guest_id, "company_id": company_id, "name": name}
        for (company_id, name), guest_id in by_name.items()
    ]


def _recover_rates(rows):
    """Backups made before rates were stored: work them out from the amounts."""
    for row in rows:
        if "base_rate" in row or row.get("duty_type") != "regular":
            continue
        amount = Decimal(row["amount"])
        if amount <= 0:
            continue
        # Each charge was rounded on its own, so the stored amounts don't add
        # back up to the total. Recompute them unrounded before taking them off.
        extra = Decimal("0")
        extra_kms = Decimal(row["extra_kms"])
        if extra_kms:
            rate = (Decimal(row["extra_kms_amount"]) / extra_kms).quantize(CENT)
            row["extra_km_rate"] = str(rate)
            extra += rate * extra_kms
        if Decimal(row["extra_hrs"]):
            hrs = _unrounded_extra_hrs(row)
            rate = (Decimal(row["extra_hrs_amount"]) / hrs).quantize(CENT)
            row["extra_hr_rate"] = str(rate)
            extra += rate * hrs
        row["base_rate"] = str(
            amount
            - extra.quantize(CENT, ROUND_HALF_UP)
            - Decimal(row["driver_bhatta"])
            - Decimal(row["parking"])
        )


def _unrounded_extra_hrs(row):
    """extra_hrs is stored rounded, which would skew the recovered rate."""
    if not row.get("start_time") or not row.get("end_time"):
        return Decimal(row["extra_hrs"])
    start = datetime.fromisoformat(f"{row['date']}T{row['start_time']}")
    end = datetime.fromisoformat(f"{row['date']}T{row['end_time']}")
    if end < start:
        end += timedelta(days=1)
    return Decimal(str((end - start).total_seconds() / 3600)) - HR_THRESHOLD
