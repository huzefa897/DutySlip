"""Replace the business data with the contents of a JSON backup."""

import base64
import datetime
import io
import re

from django.core.management.color import no_style
from django.db import connection, transaction
from PIL import Image

from api.models import (
    AuditEntry,
    BusinessSettings,
    BusinessSnapshot,
    Car,
    Company,
    CompanyRate,
    DutySlip,
    DutySlipDraft,
    Invoice,
    Guest,
)
from api.invoices.numbering import number_before_prefixes, remember_serials

from .legacy import upgrade

GITHUB_FIELDS = ("github_token", "github_username", "github_repo")
RASTER_DATA_URL = re.compile(
    r"data:image/(?:png|jpeg|gif|webp);base64,([A-Za-z0-9+/]+={0,2})"
)


def _earlier_number(row):
    """For backups made before numbers were stored."""
    created = str(row.get("created_at") or datetime.date.today())
    return {
        "serial": row["id"],
        "number": number_before_prefixes(row["id"], int(created[:4])),
    }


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


@transaction.atomic
def restore_backup(backup):
    """Replace all business data with the backup. Changes nothing on failure."""
    if backup.get("version") == "1.0":
        backup = upgrade(backup)
    current = BusinessSettings.objects.first()
    kept = {f: getattr(current, f) for f in (*GITHUB_FIELDS, "logo")} if current else {}

    remember_serials()

    for model in (
        DutySlipDraft,
        DutySlip,
        Invoice,
        CompanyRate,
        Guest,
        Company,
        Car,
        BusinessSettings,
        BusinessSnapshot,
        AuditEntry,
    ):
        # Including soft-deleted rows: a restore replaces everything
        getattr(model, "all_objects", model.objects).all().delete()

    for key, model in (
        ("companies", Company),
        ("guests", Guest),
        ("cars", Car),
        ("company_rates", CompanyRate),
    ):
        for row in backup.get(key, []):
            model.objects.create(**row)

    for row in backup.get("business_snapshots", []):
        logo = row.get("logo")
        BusinessSnapshot.objects.create(
            **{**row, "logo": logo if is_safe_logo(logo) else None}
        )

    for row in backup.get("audit_entries", []):
        AuditEntry.objects.create(**row)

    duty_slip_rows = backup.get("duty_slips", [])

    for row in backup.get("invoices", []):
        if not row.get("number"):
            row = {**row, **_earlier_number(row)}
        invoice = Invoice.objects.create(**row)
        if row.get("created_at"):
            # create() overwrites auto_now_add fields
            Invoice.all_objects.filter(pk=invoice.pk).update(
                created_at=row["created_at"]
            )

    for row in duty_slip_rows:
        DutySlip.objects.create(**row)

    for row in backup.get("duty_slip_drafts", []):
        draft = DutySlipDraft.all_objects.create(**row)
        # create() overwrites auto_now fields
        DutySlipDraft.all_objects.filter(pk=draft.pk).update(
            updated_at=row["updated_at"]
        )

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

    if "business_snapshots" not in backup:
        # Made before details were stored: use the business being restored
        business = BusinessSnapshot.current()
        Invoice.all_objects.update(business=business)
        DutySlip.all_objects.update(business=business)

    reset_sql = connection.ops.sequence_reset_sql(
        no_style(),
        [
            Company,
            Guest,
            Car,
            CompanyRate,
            Invoice,
            DutySlip,
            DutySlipDraft,
            BusinessSettings,
            BusinessSnapshot,
            AuditEntry,
        ],
    )
    with connection.cursor() as cursor:
        for statement in reset_sql:
            cursor.execute(statement)

    return {
        key: len(backup.get(key, []))
        for key in ("companies", "cars", "invoices", "duty_slips")
    }
