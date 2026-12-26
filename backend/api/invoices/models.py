from django.db import models


class Invoice(models.Model):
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
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    payment_status = models.CharField(
        max_length=20, choices=PAYMENT_STATUS_CHOICES, default="unpaid"
    )
    duty_type = models.CharField(
        max_length=20, choices=DUTY_TYPE_CHOICES, default="regular"
    )

    def __str__(self):
        return f"{self.guest_name} - {self.company.name}"
