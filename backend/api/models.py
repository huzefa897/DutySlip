"""Every model, so Django finds them and `from api.models import ...` works."""

from api.billing.models import CompanyCarRate
from api.business_settings.models import BusinessSettings
from api.companies.models import Company, Party
from api.duty_slips.models import DutySlip
from api.fleet.models import Car
from api.invoices.models import Invoice

__all__ = [
    "BusinessSettings",
    "Car",
    "Company",
    "CompanyCarRate",
    "DutySlip",
    "Invoice",
    "Party",
]
