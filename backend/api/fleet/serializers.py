import re

from rest_framework import serializers

from api.models import Car

# A model page or embed link on sketchfab.com; the 32 characters name the model
SKETCHFAB = re.compile(
    r"https://(?:www\.)?sketchfab\.com/"
    r"(?:models/|3d-models/(?:[\w-]+-)?)([0-9a-f]{32})(?![\w-])"
)


class CarSerializer(serializers.ModelSerializer):
    # Longer than what is stored, so that a whole embed snippet can be pasted
    model_url = serializers.CharField(required=False, allow_blank=True, max_length=2000)

    class Meta:
        model = Car
        exclude = ["deleted_at"]

    def validate_model_url(self, value):
        if not value:
            return ""
        found = SKETCHFAB.search(value)
        if not found:
            raise serializers.ValidationError("Paste a sketchfab.com model link.")
        return f"https://sketchfab.com/models/{found[1]}"
