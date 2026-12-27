from django.db import models, transaction

from api.business_settings.models import BusinessSnapshot

from .numbering import next_number
from api.common.models import SoftDeleteModel


class Invoice(SoftDeleteModel):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("finalised", "Finalised"),
    ]
    PAYMENT_STATUS_CHOICES = [
        ("unpaid", "Unpaid"),
        ("paid", "Paid"),
    ]
    DUTY_TYPE_CHOICES = [
        ("regular", "Regular"),
        ("outstation", "Outstation"),
    ]

    company = models.ForeignKey(
        "api.Company", on_delete=models.PROTECT, related_name="invoices"
    )
    guest = models.ForeignKey(
        "api.Guest",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoices",
    )
    guest_name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # As they were when the invoice was created
    business = models.ForeignKey(
        "api.BusinessSnapshot",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="+",
    )
    company_name = models.CharField(max_length=255, blank=True)
    company_abn = models.CharField(max_length=50, blank=True)
    # Given once, when the invoice is created; see numbering.py
    serial = models.PositiveIntegerField(unique=True, editable=False)
    number = models.CharField(max_length=40, editable=False)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES, default="unpaid"
    )
    duty_type = models.CharField(
        max_length=20, choices=DUTY_TYPE_CHOICES, default="regular"
    )

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.serial is None:
                self.serial, self.number = next_number()
            if self._state.adding:
                self.store_details()
            super().save(*args, **kwargs)

    def store_details(self):
        self.business = self.business or BusinessSnapshot.current()
        self.company_name = self.company_name or self.company.name
        self.company_abn = self.company_abn or self.company.abn

    def __str__(self):
        return f"{self.guest_name} - {self.company.name}"


class SerialMark(models.Model):
    """The highest serial issued before a restore. A restore never clears it."""

    highest = models.PositiveIntegerField()
