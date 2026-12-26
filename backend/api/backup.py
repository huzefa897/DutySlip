"""Build and restore JSON backups of the business data."""

import base64
import datetime
import io
import json
import re
from importlib import import_module

from django.apps import apps
from django.core.management.color import no_style
from django.core.serializers.json import DjangoJSONEncoder
from django.db import connection, transaction
from PIL import Image

from .models import (
    BusinessSettings,
    Car,
    Company,
    CompanyCarRate,
    DutySlip,
    Invoice,
    Party,
)

GITHUB_FIELDS = ("github_token", "github_username", "github_repo")
RASTER_DATA_URL = re.compile(
    r"data:image/(?:png|jpeg|gif|webp);base64,([A-Za-z0-9+/]+={0,2})"
)


def is_safe_logo(value):
    """True only for an embedded raster image.

    The PDF renderer fetches whatever the logo points at, and an SVG can point
    elsewhere. The content is checked too, because the renderer treats anything
    that is not a readable raster image as a possible SVG.
    """
    match = isinstance(value, str) and RASTER_DATA_URL.fullmatch(value)
    if not match:
        return False
    try:
        data = base64.b64decode(match[1], validate=True)
        with Image.open(io.BytesIO(data), formats=["PNG", "JPEG", "GIF", "WEBP"]):
            return True
    except Exception:
        return False


def get_backup_data():
    settings_rows = list(BusinessSettings.objects.values())
    for row in settings_rows:
        row.pop("github_token", None)  # never write the secret into a backup

    data = {
        "version": "1.0",
        "exported_at": datetime.datetime.now(),
        "companies": list(Company.objects.values()),
        "parties": list(Party.objects.values()),
        "cars": list(Car.objects.values()),
        "company_car_rates": list(CompanyCarRate.objects.values()),
        "invoices": list(Invoice.objects.values()),
        "trips": list(DutySlip.objects.values()),
        "business_settings": settings_rows,
    }
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))


@transaction.atomic
def restore_backup(backup):
    """Replace all business data with the backup. Changes nothing on failure."""
    current = BusinessSettings.objects.first()
    kept = {f: getattr(current, f) for f in (*GITHUB_FIELDS, "logo")} if current else {}

    for model in (
        DutySlip,
        Invoice,
        CompanyCarRate,
        Party,
        Company,
        Car,
        BusinessSettings,
    ):
        model.objects.all().delete()

    for key, model in (
        ("companies", Company),
        ("parties", Party),
        ("cars", Car),
        ("company_car_rates", CompanyCarRate),
    ):
        for row in backup.get(key, []):
            model.objects.create(**row)

    # Backups made before parties were included: rebuild them from the names
    party_ids = {}

    def resolve_party(row):
        old_id = row.get("party_id")
        if old_id is None or "parties" in backup:
            return row
        name = row.get("party_name")
        if old_id not in party_ids and name:
            party, _ = Party.objects.get_or_create(
                company_id=row["company_id"], name=name
            )
            party_ids[old_id] = party.id
        return {**row, "party_id": party_ids.get(old_id)}

    # Trips first have the more reliable party names
    trip_rows = backup.get("trips", [])
    for row in trip_rows:
        resolve_party(row)

    for row in backup.get("invoices", []):
        invoice = Invoice.objects.create(**resolve_party(row))
        if row.get("created_at"):
            # create() overwrites auto_now_add fields
            Invoice.objects.filter(pk=invoice.pk).update(created_at=row["created_at"])

    for row in trip_rows:
        DutySlip.objects.create(**resolve_party(row))

    # Backups made before rates were stored: recover them from the amounts
    if trip_rows and "base_rate" not in trip_rows[0]:
        import_module("api.migrations.0013_dutyslip_rates").recover_rates(apps, None)

    settings_rows = backup.get("business_settings") or [
        {"name": "", "abn": "", "address": "", "phone": "", "email": ""}
    ]
    for row in settings_rows:
        merged = dict(row)
        if not is_safe_logo(merged.get("logo")):
            merged["logo"] = None  # falls back to the current logo below
        for field, value in kept.items():
            if not merged.get(field):
                merged[field] = value
        # Old backups contain a token, which may since have been revoked
        if kept.get("github_token"):
            merged["github_token"] = kept["github_token"]
        BusinessSettings.objects.create(**merged)

    reset_sql = connection.ops.sequence_reset_sql(
        no_style(),
        [Company, Party, Car, CompanyCarRate, Invoice, DutySlip, BusinessSettings],
    )
    with connection.cursor() as cursor:
        for statement in reset_sql:
            cursor.execute(statement)

    return {
        key: len(backup.get(key, []))
        for key in ("companies", "cars", "invoices", "trips")
    }
