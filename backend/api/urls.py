from django.urls import path
from .backups import views as backup_views
from .billing import views as billing_views
from .business_settings import views as business_views
from .companies import views as company_views
from .duty_slips import views as duty_slip_views
from .fleet import views as fleet_views
from .invoices import views as invoice_views

urlpatterns = [
    # Companies
    path("companies/", company_views.company_list),
    path("companies/<int:pk>/", company_views.company_detail),
    # Company Car Rates
    path("companies/<int:company_id>/rates/", billing_views.company_car_rates),
    path(
        "companies/<int:company_id>/rates/<int:car_id>/",
        billing_views.delete_company_car_rate,
    ),
    # Company Parties
    path("companies/<int:company_id>/parties/", company_views.company_parties),
    path(
        "companies/<int:company_id>/invoice-parties/",
        company_views.company_invoice_parties,
    ),
    # Cars
    path("cars/", fleet_views.car_list),
    path("cars/<int:pk>/", fleet_views.car_detail),
    # Trips
    path("trips/", duty_slip_views.trip_list),
    path("trips/excel/", duty_slip_views.download_trips_excel),
    path("trips/<int:pk>/", duty_slip_views.trip_detail),
    path("trips/<int:pk>/duplicate/", duty_slip_views.duplicate_trip),
    # Invoices
    path("invoices/", invoice_views.invoice_list),
    path("invoices/bulk-excel/", invoice_views.bulk_export_excel),
    path("invoices/bulk-pdf/", invoice_views.bulk_download_invoice_pdf),
    path("invoices/<int:pk>/", invoice_views.invoice_detail),
    path("invoices/<int:pk>/edit/", invoice_views.invoice_edit),
    path("invoices/<int:pk>/edit/<int:trip_id>/", invoice_views.invoice_edit_trip),
    path("invoices/<int:pk>/assign/", invoice_views.assign_trips_to_invoice),
    path(
        "invoices/<int:pk>/remove/<int:trip_id>/",
        invoice_views.remove_trip_from_invoice,
    ),
    path("invoices/<int:pk>/status/", invoice_views.update_invoice_status),
    path(
        "invoices/<int:pk>/payment-status/", invoice_views.update_invoice_payment_status
    ),
    path("invoices/<int:pk>/pdf/", invoice_views.download_invoice_pdf),
    path("invoices/<int:pk>/excel/", invoice_views.download_invoice_excel),
    # Business Settings
    path("settings/", business_views.business_settings),
    # Backup and Restore Settings
    path("backup/", backup_views.backup_database),
    path("restore/", backup_views.restore_database),
    path("backup/github/push/", backup_views.push_backup_github),
    path("backup/github/list/", backup_views.list_github_backups),
    path("backup/github/restore/", backup_views.restore_from_github),
]
