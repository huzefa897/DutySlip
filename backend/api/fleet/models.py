from django.db import models
from api.common.models import SoftDeleteModel


class Car(SoftDeleteModel):
    name = models.CharField(max_length=100)
    base_rate = models.DecimalField(max_digits=10, decimal_places=2)
    extra_km_rate = models.DecimalField(max_digits=10, decimal_places=2)
    extra_hr_rate = models.DecimalField(max_digits=10, decimal_places=2)
    outstation_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # A Sketchfab 3D model to show on the car's page; optional
    model_url = models.CharField(max_length=200, blank=True, default="")

    def __str__(self):
        return self.name
