from rest_framework import serializers

from api.models import CompanyCarRate


class CompanyCarRateSerializer(serializers.ModelSerializer):
    car_name = serializers.CharField(source="car.name", read_only=True)

    class Meta:
        model = CompanyCarRate
        fields = "__all__"
