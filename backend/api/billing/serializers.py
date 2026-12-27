from collections.abc import Mapping

from rest_framework import serializers

from api.models import CompanyRate


class CompanyRateSerializer(serializers.ModelSerializer):
    car_name = serializers.CharField(source="car.name", read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = CompanyRate
        exclude = ["deleted_at"]


class CompanyRateInputSerializer(serializers.ModelSerializer):
    """What a request may set. A price left blank falls back to the car's."""

    class Meta:
        model = CompanyRate
        fields = [
            "car",
            "base_rate",
            "extra_km_rate",
            "extra_hr_rate",
            "outstation_rate",
        ]

    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            data = {k: None if v in ("", "null") else v for k, v in data.items()}
        return super().to_internal_value(data)
