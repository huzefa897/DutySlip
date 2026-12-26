from django.urls import path
from .backups import views as backup_views
from .billing import views as billing_views
from .business_settings import views as business_views
from .companies import views as company_views
from .duty_slips import drafts as draft_views
from .duty_slips import views as duty_slip_views
from .fleet import views as fleet_views
from .invoices import views as invoice_views

urlpatterns = [
    # Companies
    path("companies/", company_views.company_list),
    path("companies/<int:pk>/", company_views.company_detail),
    # Company Car Rates
    path("companies/<int:company_id>/rates/", billing_views.company_rates),
    path(
        "companies/<int:company_id>/rates/<int:car_id>/",
        billing_views.delete_company_car_rate,
    ),
    # Company Guests
    path("companies/<int:company_id>/guests/", company_views.company_guests),
    path(
        "companies/<int:company_id>/invoice-guests/",
        company_views.company_invoice_guests,
    ),
    # Cars
    path("cars/", fleet_views.car_list),
    path("cars/<int:pk>/", fleet_views.car_detail),
    path("cars/<int:car_id>/rates/", billing_views.car_company_rates),
    path("cars/<int:car_id>/price-history/", billing_views.car_price_history),
    # Duty slips
    path("duty-slips/", duty_slip_views.duty_slip_list),
    path("duty-slips/excel/", duty_slip_views.download_duty_slips_excel),
    path("duty-slips/<int:pk>/", duty_slip_views.duty_slip_detail),
    path("duty-slips/<int:pk>/duplicate/", duty_slip_views.duplicate_duty_slip),
    path("duty-slip-drafts/", draft_views.draft_list),
    path("duty-slip-drafts/<slug:key>/", draft_views.draft_detail),
    # Invoices
    path("invoices/", invoice_views.invoice_list),
    path("invoices/bulk-excel/", invoice_views.bulk_export_excel),
    path("invoices/bulk-pdf/", invoice_views.bulk_download_invoice_pdf),
    path("invoices/<int:pk>/", invoice_views.invoice_detail),
    path("invoices/<int:pk>/edit/", invoice_views.invoice_edit),
    path(
        "invoices/<int:pk>/edit/<int:duty_slip_id>/",
        invoice_views.invoice_edit_duty_slip,
    ),
    path("invoices/<int:pk>/assign/", invoice_views.assign_duty_slips_to_invoice),
    path(
        "invoices/<int:pk>/remove/<int:duty_slip_id>/",
        invoice_views.remove_duty_slip_from_invoice,
    ),
    path("invoices/<int:pk>/status/", invoice_views.update_invoice_status),
    path(
        "invoices/<int:pk>/payment-status/", invoice_views.update_invoice_payment_status
    ),
    path("invoices/<int:pk>/pdf/", invoice_views.download_invoice_pdf),
    path("invoices/<int:pk>/excel/", invoice_views.download_invoice_excel),
    path("invoices/<int:pk>/zip/", invoice_views.download_invoice_zip),
    # Business Settings
    path("settings/", business_views.business_settings),
    # Backup and Restore Settings
    path("backup/", backup_views.backup_database),
    path("restore/", backup_views.restore_database),
    path("backup/github/push/", backup_views.push_backup_github),
    path("backup/github/list/", backup_views.list_github_backups),
    path("backup/github/restore/", backup_views.restore_from_github),
]
