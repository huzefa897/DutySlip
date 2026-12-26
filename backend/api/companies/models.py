from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=255)
    abn = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return f"{self.name} (ABN: {self.abn})"


class Party(models.Model):
    company = models.ForeignKey(
        Company, on_delete=models.CASCADE, related_name="parties"
    )
    name = models.CharField(max_length=255)

    class Meta:
        unique_together = [("company", "name")]
        ordering = ["name"]

    def __str__(self):
        return self.name
