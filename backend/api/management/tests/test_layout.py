"""Each model lives in the package that owns it, without changing its identity."""

from django.apps import apps
from django.test import SimpleTestCase

OWNERS = {
    "AuditEntry": ("audit", "api_auditentry"),
    "Company": ("companies", "api_company"),
    "Guest": ("companies", "api_guest"),
    "Car": ("fleet", "api_car"),
    "CompanyRate": ("billing", "api_companyrate"),
    "DutySlip": ("duty_slips", "api_dutyslip"),
    "DutySlipDraft": ("duty_slips", "api_dutyslipdraft"),
    "Invoice": ("invoices", "api_invoice"),
    "SerialMark": ("invoices", "api_serialmark"),
    "BusinessSettings": ("business_settings", "api_businesssettings"),
    "BusinessSnapshot": ("business_settings", "api_businesssnapshot"),
}


class ModelLayoutTests(SimpleTestCase):
    def test_every_model_is_in_its_package_with_the_same_app_and_table(self):
        models = {m.__name__: m for m in apps.get_app_config("api").get_models()}
        self.assertEqual(set(models), set(OWNERS))
        for name, (package, table) in OWNERS.items():
            model = models[name]
            self.assertEqual(model.__module__, f"api.{package}.models", name)
            self.assertEqual(model._meta.app_label, "api", name)
            self.assertEqual(model._meta.db_table, table, name)
