from collections.abc import Mapping

from rest_framework import serializers

from api.models import DutySlip

from . import rules


class DutySlipSerializer(serializers.ModelSerializer):
    invoice_created_at = serializers.DateTimeField(
        source="invoice.created_at", read_only=True, allow_null=True
    )

    invoice_number = serializers.CharField(
        source="invoice.number", read_only=True, allow_null=True
    )

    class Meta:
        model = DutySlip
        exclude = ["business", "deleted_at"]
        read_only_fields = [
            "car_name",
            "company_name",
            "total_kms",
            "extra_kms",
            "extra_kms_amount",
            "extra_hrs",
            "extra_hrs_amount",
            "amount",
            "base_rate",
            "extra_km_rate",
            "extra_hr_rate",
            "outstation_rate",
        ]

    def to_internal_value(self, data):
        # The forms send "" for times that don't apply, such as outstation ones
        if isinstance(data, Mapping):
            blank = [n for n in ("start_time", "end_time") if data.get(n) == ""]
            if blank:
                data = data.copy()
                data.update(dict.fromkeys(blank))
        return super().to_internal_value(data)

    def validate(self, attrs):
        def value(name, default=None):
            if name in attrs:
                return attrs[name]
            return getattr(self.instance, name) if self.instance else default

        duty_type = value("duty_type", "regular")
        invoice = value("invoice")
        company = value("company")
        old_invoice = self.instance.invoice if self.instance else None

        start_kms, end_kms = value("start_kms"), value("end_kms")
        if start_kms is not None and end_kms is not None and end_kms < start_kms:
            raise serializers.ValidationError(
                {"end_kms": "End KMs cannot be less than start KMs."}
            )

        if duty_type == "regular":
            missing = {
                name: "Required for regular duty."
                for name in ("start_time", "end_time")
                if value(name) is None
            }
            if missing:
                raise serializers.ValidationError(missing)

        if invoice and not rules.same_duty_type(invoice, duty_type):
            raise serializers.ValidationError(
                {"invoice": "Duty type must match the invoice duty type."}
            )

        guest = value("guest")
        changed = not self.instance or (
            (guest, company) != (self.instance.guest, self.instance.company)
        )
        if changed and not rules.guest_belongs(guest, company):
            raise serializers.ValidationError(
                {"guest": "This guest belongs to a different company."}
            )

        moved = invoice != old_invoice
        company_changed = self.instance and company != self.instance.company
        if (
            invoice
            and (moved or company_changed)
            and not rules.same_company(invoice, company.id)
        ):
            raise serializers.ValidationError(
                {"invoice": "The invoice belongs to a different company."}
            )

        if moved and any(map(rules.is_finalised, (invoice, old_invoice))):
            raise serializers.ValidationError(
                {"invoice": "That invoice is finalised. Set it to draft first."}
            )

        return attrs
