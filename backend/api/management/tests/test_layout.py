"""Each model lives in the package that owns it, without changing its identity."""

from django.apps import apps
from django.test import SimpleTestCase

OWNERS = {
    "Company": ("companies", "api_company"),
    "Party": ("companies", "api_party"),
    "Car": ("fleet", "api_car"),
    "CompanyCarRate": ("billing", "api_companycarrate"),
    "DutySlip": ("duty_slips", "api_dutyslip"),
    "Invoice": ("invoices", "api_invoice"),
    "BusinessSettings": ("business_settings", "api_businesssettings"),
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
