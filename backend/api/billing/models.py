from django.db import models
from api.common.models import LIVE, SoftDeleteModel


class CompanyRate(SoftDeleteModel):
    company = models.ForeignKey(
        "api.Company", on_delete=models.CASCADE, related_name="company_rates"
    )
    car = models.ForeignKey(
        "api.Car", on_delete=models.CASCADE, related_name="company_rates"
    )
    base_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    extra_km_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    extra_hr_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    outstation_rate = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "car"],
                condition=LIVE,
                name="unique_live_company_rate",
            )
        ]

    def __str__(self):
        return f"{self.company.name} — {self.car.name}"
