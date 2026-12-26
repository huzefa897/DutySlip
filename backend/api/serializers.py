from rest_framework import serializers
from .models import Company, Car, Invoice, DutySlip, BusinessSettings, CompanyCarRate


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = "__all__"


class CarSerializer(serializers.ModelSerializer):
    class Meta:
        model = Car
        fields = "__all__"


class DutySlipSerializer(serializers.ModelSerializer):
    car_name = serializers.CharField(source="car.name", read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    invoice_created_at = serializers.DateTimeField(
        source="invoice.created_at", read_only=True, allow_null=True
    )

    class Meta:
        model = DutySlip
        fields = "__all__"
        read_only_fields = [
            "total_kms",
            "extra_kms",
            "extra_kms_amount",
            "extra_hrs",
            "extra_hrs_amount",
            "row_total",
            "base_rate",
            "extra_km_rate",
            "extra_hr_rate",
            "outstation_rate",
        ]

    def validate(self, attrs):
        def value(name, default=None):
            if name in attrs:
                return attrs[name]
            return getattr(self.instance, name) if self.instance else default

        trip_type = value("trip_type", "regular")
        invoice = value("invoice")
        company = value("company")
        old_invoice = self.instance.invoice if self.instance else None

        start_kms, end_kms = value("start_kms"), value("end_kms")
        if start_kms is not None and end_kms is not None and end_kms < start_kms:
            raise serializers.ValidationError(
                {"end_kms": "End KMs cannot be less than start KMs."}
            )

        if trip_type == "regular":
            missing = {
                name: "Required for a regular trip."
                for name in ("start_time", "end_time")
                if value(name) is None
            }
            if missing:
                raise serializers.ValidationError(missing)

        if invoice and invoice.invoice_type != trip_type:
            raise serializers.ValidationError(
                {"invoice": "Trip type must match the invoice type."}
            )

        moved = invoice != old_invoice
        company_changed = self.instance and company != self.instance.company
        if invoice and (moved or company_changed) and invoice.company != company:
            raise serializers.ValidationError(
                {"invoice": "The invoice belongs to a different company."}
            )

        if moved and any(i and i.status == "finalised" for i in (invoice, old_invoice)):
            raise serializers.ValidationError(
                {"invoice": "That invoice is finalised. Set it to draft first."}
            )

        return attrs


class InvoiceSerializer(serializers.ModelSerializer):
    trips = DutySlipSerializer(many=True, read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    party_name = serializers.CharField(read_only=True)

    class Meta:
        model = Invoice
        fields = [
            "id",
            "company",
            "company_name",
            "party",
            "party_name",
            "invoice_type",
            "status",
            "payment_status",
            "grand_total",
            "created_at",
            "trips",
        ]
        read_only_fields = ["grand_total", "created_at", "party_name", "company_name"]


class BusinessSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessSettings
        fields = "__all__"
        extra_kwargs = {"github_token": {"write_only": True}}


class CompanyCarRateSerializer(serializers.ModelSerializer):
    car_name = serializers.CharField(source="car.name", read_only=True)

    class Meta:
        model = CompanyCarRate
        fields = "__all__"
