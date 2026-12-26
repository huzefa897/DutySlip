from django.db import models


class CompanyRate(models.Model):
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
        unique_together = ("company", "car")

    def __str__(self):
        return f"{self.company.name} — {self.car.name}"
