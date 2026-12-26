from django.urls import path
from . import views
from .backups import views as backup_views

urlpatterns = [
    # Companies
    path("companies/", views.company_list),
    path("companies/<int:pk>/", views.company_detail),
    # Company Car Rates
    path("companies/<int:company_id>/rates/", views.company_car_rates),
    path(
        "companies/<int:company_id>/rates/<int:car_id>/", views.delete_company_car_rate
    ),
    # Company Parties
    path("companies/<int:company_id>/parties/", views.company_parties),
    path("companies/<int:company_id>/invoice-parties/", views.company_invoice_parties),
    # Cars
    path("cars/", views.car_list),
    path("cars/<int:pk>/", views.car_detail),
    # Trips
    path("trips/", views.trip_list),
    path("trips/excel/", views.download_trips_excel),
    path("trips/<int:pk>/", views.trip_detail),
    path("trips/<int:pk>/duplicate/", views.duplicate_trip),
    # Invoices
    path("invoices/", views.invoice_list),
    path("invoices/bulk-excel/", views.bulk_export_excel),
    path("invoices/bulk-pdf/", views.bulk_download_invoice_pdf),
    path("invoices/<int:pk>/", views.invoice_detail),
    path("invoices/<int:pk>/edit/", views.invoice_edit),
    path("invoices/<int:pk>/edit/<int:trip_id>/", views.invoice_edit_trip),
    path("invoices/<int:pk>/assign/", views.assign_trips_to_invoice),
    path("invoices/<int:pk>/remove/<int:trip_id>/", views.remove_trip_from_invoice),
    path("invoices/<int:pk>/status/", views.update_invoice_status),
    path("invoices/<int:pk>/payment-status/", views.update_invoice_payment_status),
    path("invoices/<int:pk>/pdf/", views.download_invoice_pdf),
    path("invoices/<int:pk>/excel/", views.download_invoice_excel),
    # Business Settings
    path("settings/", views.business_settings),
    # Backup and Restore Settings
    path("backup/", backup_views.backup_database),
    path("restore/", backup_views.restore_database),
    path("backup/github/push/", backup_views.push_backup_github),
    path("backup/github/list/", backup_views.list_github_backups),
    path("backup/github/restore/", backup_views.restore_from_github),
]
