from rest_framework import serializers

from api.audit.log import latest_status_changes
from api.duty_slips.rules import guest_belongs
from api.duty_slips.serializers import DutySlipSerializer
from api.models import Invoice


class InvoiceSerializer(serializers.ModelSerializer):
    duty_slips = DutySlipSerializer(many=True, read_only=True)
    status_log = serializers.SerializerMethodField()
    guest_name = serializers.CharField(read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "number",
            "company",
            "company_name",
            "company_abn",
            "guest",
            "guest_name",
            "duty_type",
            "status",
            "payment_status",
            "total",
            "created_at",
            "duty_slips",
            "status_log",
        ]
        read_only_fields = [
            "number",
            "total",
            "created_at",
            "guest_name",
            "company_name",
            "company_abn",
        ]

    def validate(self, attrs):
        guest, company = attrs.get("guest"), attrs.get("company")
        if company and not guest_belongs(guest, company):
            raise serializers.ValidationError(
                {"guest": "This guest belongs to a different company."}
            )
        return attrs

    def get_status_log(self, invoice):
        """When each status was last set, and by whom."""
        if not hasattr(self, "_changes"):
            # Looked up once for the whole list
            listed = self.root.instance
            invoices = listed if hasattr(listed, "__iter__") else [invoice]
            self._changes = latest_status_changes([i.pk for i in invoices])
        return self._changes.get(invoice.pk, {})
