from django.db import models

from api.business_settings.models import BusinessSnapshot
from api.common.models import SoftDeleteModel


class DutySlip(SoftDeleteModel):
    DUTY_TYPE_CHOICES = [
        ("regular", "Regular"),
        ("outstation", "Outstation"),
    ]

    invoice = models.ForeignKey(
        "api.Invoice",
        on_delete=models.SET_NULL,
        related_name="duty_slips",
        null=True,
        blank=True,
    )
    company = models.ForeignKey(
        "api.Company", on_delete=models.PROTECT, related_name="duty_slips"
    )
    guest = models.ForeignKey(
        "api.Guest",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="duty_slips",
    )
    guest_name = models.CharField(max_length=255)
    duty_type = models.CharField(
        max_length=20, choices=DUTY_TYPE_CHOICES, default="regular"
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

    # Amount
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    notes = models.TextField(blank=True, null=True)

    # As they were when the slip was created
    business = models.ForeignKey(
        "api.BusinessSnapshot",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    company_name = models.CharField(max_length=255, blank=True)
    car_name = models.CharField(max_length=100, blank=True)

    def save(self, *args, **kwargs):
        if self._state.adding:
            self.business = self.business or BusinessSnapshot.current()
        self.company_name = self.company_name or self.company.name
        self.car_name = self.car_name or self.car.name
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.date} - {self.car_name} - {self.guest_name} ({self.duty_type})"


class DutySlipDraft(SoftDeleteModel):
    """An unfinished new duty slip, autosaved. It is not a duty slip."""

    # Chosen by the browser, and never reused, even once discarded
    key = models.CharField(max_length=40, unique=True)
    # The form as typed: incomplete and unpriced
    data = models.JSONField(default=dict)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Draft {self.key}"
