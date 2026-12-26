from rest_framework import serializers

from api.models import BusinessSettings, BusinessSnapshot


class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSettings
        fields = "__all__"
        extra_kwargs = {"github_token": {"write_only": True}}


class BusinessSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSnapshot
        fields = list(BusinessSnapshot.FIELDS)


def with_business(data, record):
    """A response for one record, with the business details it was created with."""
    business = record.business
    data["business_details"] = (
        BusinessSnapshotSerializer(business).data if business else None
    )
    return data
