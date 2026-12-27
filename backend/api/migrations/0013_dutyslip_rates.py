from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.db import migrations, models


def unrounded_extra_hrs(trip):
    """extra_hrs is stored rounded, which would skew the recovered rate."""
    if not trip.start_time or not trip.end_time:
        return trip.extra_hrs
    start = datetime.combine(trip.date, trip.start_time)
    end = datetime.combine(trip.date, trip.end_time)
    if end < start:
        end += timedelta(days=1)
    return Decimal(str((end - start).total_seconds() / 3600)) - 8


def recover_rates(apps, schema_editor):
    """Work out the rates existing regular slips were priced at."""
    DutySlip = apps.get_model("api", "DutySlip")
    cent = Decimal("0.01")
    for trip in DutySlip.objects.filter(trip_type="regular", row_total__gt=0):
        # Each charge was rounded on its own, so the stored amounts don't add
        # back up to the total. Recompute them unrounded before taking them off.
        extra = Decimal("0")
        if trip.extra_kms:
            trip.extra_km_rate = (trip.extra_kms_amount / trip.extra_kms).quantize(cent)
            extra += trip.extra_km_rate * trip.extra_kms
        if trip.extra_hrs:
            hrs = unrounded_extra_hrs(trip)
            trip.extra_hr_rate = (trip.extra_hrs_amount / hrs).quantize(cent)
            extra += trip.extra_hr_rate * hrs
        trip.base_rate = (
            trip.row_total
            - extra.quantize(cent, ROUND_HALF_UP)
            - trip.driver_bhatta
            - trip.parking
        )
        trip.save(update_fields=["base_rate", "extra_km_rate", "extra_hr_rate"])


class Migration(migrations.Migration):
    dependencies = [("api", "0012_dutyslip_party_fk")]

    operations = [
        *[
            migrations.AddField(
                model_name="dutyslip",
                name=name,
                field=models.DecimalField(
                    blank=True, decimal_places=2, max_digits=10, null=True
                ),
            )
            for name in ("base_rate", "extra_km_rate", "extra_hr_rate")
        ],
        migrations.RunPython(recover_rates, migrations.RunPython.noop),
    ]
