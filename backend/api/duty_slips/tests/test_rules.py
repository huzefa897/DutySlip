from types import SimpleNamespace as Row

from django.test import SimpleTestCase

from api.duty_slips import rules


class AssignmentRuleTests(SimpleTestCase):
    invoice = Row(company_id=1, duty_type="regular", status="draft")

    def test_a_guest_belongs_to_one_company(self):
        self.assertTrue(rules.guest_belongs(None, Row(id=1)))
        self.assertTrue(rules.guest_belongs(Row(company_id=1), Row(id=1)))
        self.assertFalse(rules.guest_belongs(Row(company_id=2), Row(id=1)))

    def test_a_slip_matches_its_invoice(self):
        self.assertTrue(rules.same_company(self.invoice, 1))
        self.assertFalse(rules.same_company(self.invoice, 2))
        self.assertTrue(rules.same_duty_type(self.invoice, "regular"))
        self.assertFalse(rules.same_duty_type(self.invoice, "outstation"))

    def test_only_a_finalised_invoice_is_locked(self):
        self.assertFalse(rules.is_finalised(None))
        self.assertFalse(rules.is_finalised(self.invoice))
        self.assertTrue(rules.is_finalised(Row(status="finalised")))
