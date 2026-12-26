from django.db import models
from api.common.models import LIVE, SoftDeleteModel


class Company(SoftDeleteModel):
    name = models.CharField(max_length=255)
    abn = models.CharField(max_length=50)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["abn"], condition=LIVE, name="unique_live_company_abn"
            )
        ]

    def __str__(self):
        return f"{self.name} (ABN: {self.abn})"


class Guest(SoftDeleteModel):
    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="guests"
    )
    name = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "name"], condition=LIVE, name="unique_live_guest"
            )
        ]
        ordering = ["name"]

    def __str__(self):
        return self.name
