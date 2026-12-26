from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from api.models import Company


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        exclude = ["deleted_at"]
        # Stated here because DRF doesn't check a unique constraint that only
        # covers live rows. Company.objects leaves deleted companies out.
        extra_kwargs = {
            "abn": {
                "validators": [
                    UniqueValidator(
                        queryset=Company.objects.all(),
                        message="A company with this ABN already exists.",
                    )
                ]
            }
        }
