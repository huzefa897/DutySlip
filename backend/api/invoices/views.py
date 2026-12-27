import datetime
from io import BytesIO

from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from openpyxl import Workbook
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.billing.calculators import display_hours
from api.common.money import currency_symbol
from api.duty_slips.serializers import DutySlipSerializer
from api.duty_slips.services import compute_invoice_total
from api.duty_slips.views import delete_response, update_response
from api.models import BusinessSettings, DutySlip, Invoice

from .excel import build_invoice_sheet
from .pdf import build_invoice_html
from .reference import invoice_reference
from .serializers import InvoiceSerializer


@api_view(["GET", "POST"])
def invoice_list(request):
    if request.method == "GET":
        invoices = Invoice.objects.all().order_by("-created_at")
        return Response(InvoiceSerializer(invoices, many=True).data)

    serializer = InvoiceSerializer(data=request.data)
    if serializer.is_valid():
        invoice = serializer.save()
        if invoice.party:
            invoice.party_name = invoice.party.name
            invoice.save(update_fields=["party_name"])
        return Response(InvoiceSerializer(invoice).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "DELETE"])
def invoice_detail(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response(
            {"error": "Invoice not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        return Response(InvoiceSerializer(invoice).data)

    if request.method == "DELETE":
        invoice.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
def invoice_edit(request, pk):
    """An invoice and only its own duty slips, for the invoice edit page."""
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response(
            {"error": "Invoice not found"}, status=status.HTTP_404_NOT_FOUND
        )

    trips = invoice.trips.select_related("car", "company").order_by("date", "id")
    serializer = InvoiceSerializer(invoice)
    # Left out before serializing, or every slip would be read twice
    serializer.fields.pop("trips")
    data = serializer.data
    return Response(
        {"invoice": data, "duty_slips": DutySlipSerializer(trips, many=True).data}
    )


@api_view(["PUT", "DELETE"])
@transaction.atomic
def invoice_edit_trip(request, pk, trip_id):
    """Change or delete one duty slip of this invoice; other slips are a 404."""
    try:
        # Locked, so the slip can't move to another invoice while being changed
        trip = DutySlip.objects.select_for_update().get(pk=trip_id, invoice_id=pk)
    except DutySlip.DoesNotExist:
        return Response(
            {"error": "Trip not found on this invoice"},
            status=status.HTTP_404_NOT_FOUND,
        )

    if request.method == "DELETE":
        return delete_response(trip)

    # The slip stays on this invoice whatever the request says
    data = request.data.copy()
    data["invoice"] = trip.invoice_id
    return update_response(trip, data)


@api_view(["POST"])
def assign_trips_to_invoice(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response(
            {"error": "Invoice not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if invoice.status == "finalised":
        return Response(
            {"error": "This invoice is finalised. Set it to draft first."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    trip_ids = request.data.get("trip_ids", [])
    trips = DutySlip.objects.filter(id__in=trip_ids)

    if trips.exclude(company=invoice.company).exists():
        return Response(
            {"error": "Selected trips must belong to the invoice's company."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    previous = list(
        Invoice.objects.filter(trips__in=trips).exclude(pk=invoice.pk).distinct()
    )
    if any(other.status == "finalised" for other in previous):
        return Response(
            {"error": "A selected trip is already on a finalised invoice."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    mismatched = trips.exclude(trip_type=invoice.invoice_type)
    if mismatched.exists():
        return Response(
            {"error": "Selected trips must match the invoice type."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    trips.update(invoice=invoice)
    for other in previous:
        compute_invoice_total(other)
    compute_invoice_total(invoice)
    return Response(InvoiceSerializer(invoice).data)


@api_view(["POST"])
def remove_trip_from_invoice(request, pk, trip_id):
    try:
        invoice = Invoice.objects.get(pk=pk)
        trip = DutySlip.objects.get(pk=trip_id, invoice=invoice)
    except (Invoice.DoesNotExist, DutySlip.DoesNotExist):
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    trip.invoice = None
    trip.save()
    compute_invoice_total(invoice)
    return Response(InvoiceSerializer(invoice).data)


@api_view(["PATCH"])
def update_invoice_status(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    new_status = request.data.get("status")
    if new_status not in ["draft", "finalised"]:
        return Response({"error": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)

    invoice.status = new_status
    invoice.save()
    return Response(InvoiceSerializer(invoice).data)


@api_view(["PATCH"])
def update_invoice_payment_status(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    new_status = request.data.get("payment_status")
    if new_status not in ["unpaid", "paid"]:
        return Response(
            {"error": "Invalid payment status"}, status=status.HTTP_400_BAD_REQUEST
        )

    invoice.payment_status = new_status
    invoice.save()
    return Response(InvoiceSerializer(invoice).data)


@api_view(["GET"])
def download_invoice_pdf(request, pk):
    try:
        invoice = Invoice.objects.select_related("company").get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=404)

    trips = (
        DutySlip.objects.filter(invoice=invoice).select_related("car").order_by("date")
    )
    trips_with_totals = []
    for trip in trips:
        trip.total_hrs = display_hours(trip)
        trips_with_totals.append(trip)

    biz = BusinessSettings.objects.first()
    currency = currency_symbol(biz)
    invoice_ref = invoice_reference(invoice)
    logo_url = biz.logo if biz and biz.logo else ""
    today = datetime.date.today().strftime("%d %B %Y")

    pdf = build_invoice_html(
        invoice,
        trips_with_totals,
        biz,
        currency,
        invoice_ref,
        logo_url,
        today,
        request.build_absolute_uri(),
    ).write_pdf()
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="invoice-{invoice_ref}.pdf"'
    )
    return response


@api_view(["GET"])
def download_invoice_excel(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("company"), pk=pk)
    trips = list(
        DutySlip.objects.filter(invoice=invoice).select_related("car").order_by("date")
    )
    biz = BusinessSettings.objects.first()
    currency = currency_symbol(biz)
    invoice_ref = invoice_reference(invoice)

    wb = Workbook()
    ws = wb.active
    ws.title = "Invoice"
    build_invoice_sheet(ws, invoice, trips, biz, currency, invoice_ref)

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    response = HttpResponse(
        buf.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="invoice-{invoice_ref}.xlsx"'
    )
    return response


@api_view(["POST"])
def bulk_download_invoice_pdf(request):
    ids = request.data.get("ids", [])
    if not ids:
        return Response({"error": "No invoice IDs provided."}, status=400)

    invoices = (
        Invoice.objects.filter(id__in=ids).select_related("company").order_by("id")
    )
    biz = BusinessSettings.objects.first()
    currency = currency_symbol(biz)
    today = datetime.date.today().strftime("%d %B %Y")
    request_base_url = request.build_absolute_uri()

    documents = []
    valid_refs = []
    for invoice in invoices:
        trips = (
            DutySlip.objects.filter(invoice=invoice)
            .select_related("car")
            .order_by("date")
        )
        trips_with_totals = []
        for trip in trips:
            trip.total_hrs = display_hours(trip)
            trips_with_totals.append(trip)

        invoice_ref = invoice_reference(invoice)
        logo_url = biz.logo if biz and biz.logo else ""

        documents.append(
            build_invoice_html(
                invoice,
                trips_with_totals,
                biz,
                currency,
                invoice_ref,
                logo_url,
                today,
                request_base_url,
            )
        )
        valid_refs.append(invoice_ref)

    if not documents:
        return Response({"error": "No valid invoices found."}, status=404)

    pages = []
    for document in documents:
        pages.extend(document.pages)

    combined_pdf = documents[0].copy(pages=pages).write_pdf()
    response = HttpResponse(combined_pdf, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="invoices-export-{datetime.date.today().strftime("%Y%m%d")}.pdf"'
    )
    return response


@api_view(["POST"])
def bulk_export_excel(request):
    ids = request.data.get("ids", [])
    if not ids:
        return Response({"error": "No invoice IDs provided."}, status=400)

    invoices = (
        Invoice.objects.filter(id__in=ids).select_related("company").order_by("id")
    )
    biz = BusinessSettings.objects.first()
    currency = currency_symbol(biz)

    wb = Workbook()
    wb.remove(wb.active)  # remove default blank sheet

    for invoice in invoices:
        trips = list(
            DutySlip.objects.filter(invoice=invoice)
            .select_related("car")
            .order_by("date")
        )
        invoice_ref = invoice_reference(invoice)
        ws = wb.create_sheet(title=f"INV-{str(invoice.id).zfill(3)}")
        build_invoice_sheet(ws, invoice, trips, biz, currency, invoice_ref)

    if not wb.sheetnames:
        return Response({"error": "No valid invoices found."}, status=404)

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    today = datetime.date.today().strftime("%Y%m%d")
    response = HttpResponse(
        buf.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="invoices-export-{today}.xlsx"'
    )
    return response
