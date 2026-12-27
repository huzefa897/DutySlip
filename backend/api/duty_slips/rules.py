"""Which duty slips, guests and invoices may go together.

Each caller words its own refusal; the rule itself is only written here.
"""


def guest_belongs(guest, company):
    return not guest or guest.company_id == company.id


def same_company(invoice, company_id):
    return invoice.company_id == company_id


def same_duty_type(invoice, duty_type):
    return invoice.duty_type == duty_type


def is_finalised(invoice):
    """A finalised invoice and its duty slips are locked until it is reopened."""
    return bool(invoice) and invoice.status == "finalised"
