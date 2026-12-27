from django.contrib import admin
from .models import (
    Company,
    Car,
    Invoice,
    DutySlip,
    BusinessSettings,
    CompanyRate,
    Guest,
    AuditEntry,
)

admin.site.register(Company)
admin.site.register(Car)
admin.site.register(Invoice)
admin.site.register(DutySlip)
admin.site.register(BusinessSettings)
admin.site.register(CompanyRate)
admin.site.register(Guest)
admin.site.register(AuditEntry)
