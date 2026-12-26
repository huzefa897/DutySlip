from rest_framework import serializers

from api.duty_slips.serializers import DutySlipSerializer
from api.models import Invoice


class InvoiceSerializer(serializers.ModelSerializer):
    duty_slips = DutySlipSerializer(many=True, read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    guest_name = serializers.CharField(read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "company",
            "company_name",
            "guest",
            "guest_name",
            "duty_type",
            "status",
            "payment_status",
            "total",
            "created_at",
            "duty_slips",
        ]
        read_only_fields = ["total", "created_at", "guest_name", "company_name"]
