from rest_framework import serializers

from api.models import Car


class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        exclude = ["deleted_at"]
