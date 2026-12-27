from rest_framework import serializers

from api.models import BusinessSettings


class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSettings
        fields = "__all__"
        extra_kwargs = {"github_token": {"write_only": True}}
