from django.db import models


class DutySlip(models.Model):
    TRIP_TYPE_CHOICES = [
        ("regular", "Regular"),
        ("outstation", "Outstation"),
    ]

    invoice = models.ForeignKey(
        "api.Invoice",
        on_delete=models.SET_NULL,
        related_name="trips",
        null=True,
        blank=True,
    )
    company = models.ForeignKey(
        "api.Company", on_delete=models.PROTECT, related_name="trips"
    )
    party = models.ForeignKey(
        "api.Party",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="trips",
    )
    party_name = models.CharField(max_length=255)
    trip_type = models.CharField(
        max_length=20, choices=TRIP_TYPE_CHOICES, default="regular"
    )
    date = models.DateField()
    car = models.ForeignKey("api.Car", on_delete=models.PROTECT)

    # KMs
    start_kms = models.DecimalField(max_digits=10, decimal_places=2)
    end_kms = models.DecimalField(max_digits=10, decimal_places=2)
    total_kms = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_kms = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_kms_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Time — optional for outstation
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    extra_hrs = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_hrs_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Rates used when the slip was priced, so later rate changes don't alter it
    base_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    extra_km_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    extra_hr_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    # Outstation
    outstation_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Charges
    driver_bhatta = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    parking = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Row total
    row_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.date} - {self.car.name} - {self.party_name} ({self.trip_type})"
