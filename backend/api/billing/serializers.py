from rest_framework import serializers

from api.models import CompanyRate


class CompanyRateSerializer(serializers.ModelSerializer):
    car_name = serializers.CharField(source="car.name", read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = CompanyRate
        exclude = ["deleted_at"]
