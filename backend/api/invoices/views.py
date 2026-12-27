import datetime
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from openpyxl import Workbook
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.business_settings.serializers import with_business
from api.common.money import currency_symbol
from api.duty_slips.pdf import duty_slips_document
from api.duty_slips.serializers import DutySlipSerializer
from api.duty_slips.services import lock_invoices
from api.duty_slips.views import delete_response, update_response
from api.models import BusinessSettings, DutySlip, Invoice

from .excel import build_invoice_sheet
from .pdf import invoice_document
from . import services
from .serializers import InvoiceSerializer


def business_of(record):
    """The details it was created with; today's only if none were set up then."""
    return record.business or BusinessSettings.objects.first()


def file_name(number):
    return number.replace("/", "-")


@api_view(["GET", "POST"])
def invoice_list(request):
    if request.method == "GET":
        invoices = Invoice.objects.all().order_by("-created_at")
        return Response(InvoiceSerializer(invoices, many=True).data)

    serializer = InvoiceSerializer(data=request.data)
    if serializer.is_valid():
        invoice = services.create_invoice(serializer)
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
        return Response(with_business(InvoiceSerializer(invoice).data, invoice))

    if request.method == "DELETE":
        services.delete_invoice(invoice)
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

    duty_slips = invoice.duty_slips.select_related("car", "company").order_by(
        "date", "id"
    )
    serializer = InvoiceSerializer(invoice)
    # Left out before serializing, or every slip would be read twice
    serializer.fields.pop("duty_slips")
    data = serializer.data
    with_business(data, invoice)
    return Response(
        {"invoice": data, "duty_slips": DutySlipSerializer(duty_slips, many=True).data}
    )


@api_view(["PUT", "DELETE"])
@transaction.atomic
def invoice_edit_duty_slip(request, pk, duty_slip_id):
    """Change or delete one duty slip of this invoice; other slips are a 404."""
    # Invoice first, then slip; see lock_invoices
    lock_invoices(Invoice(pk=pk))
    try:
        # Locked, so the slip can't move to another invoice while being changed
        duty_slip = DutySlip.objects.select_for_update().get(
            pk=duty_slip_id, invoice_id=pk
        )
    except DutySlip.DoesNotExist:
        return Response(
            {"error": "Duty slip not found on this invoice"},
            status=status.HTTP_404_NOT_FOUND,
        )

    if request.method == "DELETE":
        return delete_response(duty_slip)

    # The slip stays on this invoice whatever the request says
    data = request.data.copy()
    data["invoice"] = duty_slip.invoice_id
    return update_response(duty_slip, data)


@api_view(["POST"])
def assign_duty_slips_to_invoice(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response(
            {"error": "Invoice not found"}, status=status.HTTP_404_NOT_FOUND
        )

    duty_slip_ids = request.data.get("duty_slip_ids", [])
    invoice = services.assign_duty_slips(invoice, duty_slip_ids)
    return Response(InvoiceSerializer(invoice).data)


@api_view(["POST"])
def remove_duty_slip_from_invoice(request, pk, duty_slip_id):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    invoice = services.remove_duty_slip(invoice, duty_slip_id)
    return Response(InvoiceSerializer(invoice).data)


@api_view(["PATCH"])
def update_invoice_status(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    invoice = services.set_status(invoice, request.data.get("status"))
    return Response(InvoiceSerializer(invoice).data)


@api_view(["PATCH"])
def update_invoice_payment_status(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

    invoice = services.set_payment_status(invoice, request.data.get("payment_status"))
    return Response(InvoiceSerializer(invoice).data)


@api_view(["GET"])
def download_invoice_pdf(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
    except Invoice.DoesNotExist:
        return Response({"error": "Not found"}, status=404)

    pdf = invoice_document(
        invoice, business_of(invoice), request.build_absolute_uri()
    ).write_pdf()
    invoice_ref = invoice.number
    response = HttpResponse(pdf, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="invoice-{file_name(invoice_ref)}.pdf"'
    )
    return response


@api_view(["GET"])
def download_invoice_zip(request, pk):
    """The invoice and all its duty slips, as two PDFs in one file."""
    invoice = get_object_or_404(Invoice.objects, pk=pk)
    base_url = request.build_absolute_uri()
    name = file_name(invoice.number)
    documents = {
        f"invoice-{name}.pdf": invoice_document(invoice, business_of(invoice), base_url)
    }
    duty_slips = list(invoice.duty_slips.order_by("date", "id"))
    if duty_slips:
        documents[f"duty-slips-{name}.pdf"] = duty_slips_document(
            duty_slips, business_of, base_url
        )

    buf = BytesIO()
    with ZipFile(buf, "w", ZIP_DEFLATED) as archive:
        for filename, document in documents.items():
            archive.writestr(filename, document.write_pdf())
    response = HttpResponse(buf.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="invoice-{name}.zip"'
    return response


@api_view(["GET"])
def download_invoice_excel(request, pk):
    invoice = get_object_or_404(Invoice.objects, pk=pk)
    duty_slips = list(
        DutySlip.objects.filter(invoice=invoice).select_related("car").order_by("date")
    )
    biz = business_of(invoice)
    currency = currency_symbol(biz)
    invoice_ref = invoice.number

    wb = Workbook()
    ws = wb.active
    ws.title = "Invoice"
    build_invoice_sheet(ws, invoice, duty_slips, biz, currency, invoice_ref)

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    response = HttpResponse(
        buf.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="invoice-{file_name(invoice_ref)}.xlsx"'
    )
    return response


@api_view(["POST"])
def bulk_download_invoice_pdf(request):
    ids = request.data.get("ids", [])
    if not ids:
        return Response({"error": "No invoice IDs provided."}, status=400)

    invoices = Invoice.objects.filter(id__in=ids).order_by("id")
    base_url = request.build_absolute_uri()
    documents = [
        invoice_document(invoice, business_of(invoice), base_url)
        for invoice in invoices
    ]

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

    invoices = Invoice.objects.filter(id__in=ids).order_by("id")
    wb = Workbook()
    wb.remove(wb.active)  # remove default blank sheet

    for invoice in invoices:
        duty_slips = list(DutySlip.objects.filter(invoice=invoice).order_by("date"))
        invoice_ref = invoice.number
        ws = wb.create_sheet(title=f"INV-{str(invoice.id).zfill(3)}")
        biz = business_of(invoice)
        build_invoice_sheet(
            ws, invoice, duty_slips, biz, currency_symbol(biz), invoice_ref
        )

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
