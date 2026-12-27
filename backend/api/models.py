"""Every model, so Django finds them and `from api.models import ...` works."""

from api.audit.models import AuditEntry
from api.billing.models import CompanyRate
from api.business_settings.models import BusinessSettings, BusinessSnapshot
from api.companies.models import Company, Guest
from api.duty_slips.models import DutySlip, DutySlipDraft
from api.fleet.models import Car
from api.invoices.models import Invoice, SerialMark

__all__ = [
    "AuditEntry",
    "BusinessSettings",
    "BusinessSnapshot",
    "Car",
    "Company",
    "CompanyRate",
    "DutySlip",
    "DutySlipDraft",
    "Invoice",
    "SerialMark",
    "Guest",
]
