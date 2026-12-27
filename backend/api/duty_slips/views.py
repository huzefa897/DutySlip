import datetime
from io import BytesIO

from django.db import transaction
from django.http import HttpResponse
from openpyxl import Workbook
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.audit.log import record
from api.billing.calculators import compute_duty_slip
from api.business_settings.serializers import with_business
from api.common.money import currency_symbol
from api.models import BusinessSettings, DutySlip

from .excel import build_duty_slips_sheet
from .serializers import DutySlipSerializer
from .services import create_duty_slip, delete_duty_slip, update_duty_slip


def id_list(ids):
    return [int(value) for value in ids.split(",") if value.strip().isdigit()]


@api_view(["GET", "POST"])
def duty_slip_list(request):
    if request.method == "GET":
        duty_slips = DutySlip.objects.select_related("invoice").order_by("-date")
        ids = request.query_params.get("ids", "")
        if not ids:
            return Response(DutySlipSerializer(duty_slips, many=True).data)
        # Named slips are being shown as documents, so their details come too
        duty_slips = duty_slips.filter(id__in=id_list(ids))
        return Response(
            [with_business(DutySlipSerializer(s).data, s) for s in duty_slips]
        )

    serializer = DutySlipSerializer(data=request.data)
    if serializer.is_valid():
        duty_slip = create_duty_slip(serializer)
        return Response(
            DutySlipSerializer(duty_slip).data, status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def duty_slip_detail(request, pk):
    try:
        duty_slip = DutySlip.objects.get(pk=pk)
    except DutySlip.DoesNotExist:
        return Response(
            {"error": "Duty slip not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        data = DutySlipSerializer(duty_slip).data
        return Response(with_business(data, duty_slip))

    if request.method == "PUT":
        return update_response(duty_slip, request.data)

    if request.method == "DELETE":
        return delete_response(duty_slip)


def update_response(duty_slip, data):
    serializer = DutySlipSerializer(duty_slip, data=data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return Response(DutySlipSerializer(update_duty_slip(serializer)).data)


def delete_response(duty_slip):
    delete_duty_slip(duty_slip)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
def duplicate_duty_slip(request, pk):
    try:
        duty_slip = DutySlip.objects.get(pk=pk)
    except DutySlip.DoesNotExist:
        return Response(
            {"error": "Duty slip not found"}, status=status.HTTP_404_NOT_FOUND
        )

    with transaction.atomic():
        new_duty_slip = _duplicate(duty_slip)
    return Response(
        DutySlipSerializer(new_duty_slip).data, status=status.HTTP_201_CREATED
    )


def _duplicate(duty_slip):
    new_duty_slip = DutySlip.objects.create(
        invoice=None,
        company=duty_slip.company,
        guest=duty_slip.guest,
        guest_name=duty_slip.guest_name,
        duty_type=duty_slip.duty_type,
        date=duty_slip.date,
        car=duty_slip.car,
        start_kms=duty_slip.start_kms,
        end_kms=duty_slip.end_kms,
        start_time=duty_slip.start_time,
        end_time=duty_slip.end_time,
        driver_bhatta=duty_slip.driver_bhatta,
        parking=duty_slip.parking,
        notes=duty_slip.notes,
    )
    new_duty_slip = compute_duty_slip(new_duty_slip)
    new_duty_slip.save()
    record("created", new_duty_slip)
    return new_duty_slip


@api_view(["GET"])
def download_duty_slips_excel(request):
    qs = DutySlip.objects.select_related("car", "company", "invoice")
    ids = request.query_params.get("ids", "")
    if ids:
        qs = qs.filter(id__in=id_list(ids))
    else:
        guest_name = request.query_params.get("guest_name", "").strip()
        company = request.query_params.get("company", "").strip()
        car = request.query_params.get("car", "").strip()
        duty_type = request.query_params.get("duty_type", "").strip()
        date_from = request.query_params.get("date_from", "").strip()
        date_to = request.query_params.get("date_to", "").strip()

        if guest_name:
            qs = qs.filter(guest_name__icontains=guest_name)
        if company:
            qs = qs.filter(company_id=company)
        if car:
            qs = qs.filter(car_id=car)
        if duty_type:
            qs = qs.filter(duty_type=duty_type)
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)

    duty_slips = list(qs.order_by("-date", "-id"))
    biz = BusinessSettings.objects.first()
    currency = currency_symbol(biz)
    report_date = datetime.date.today().strftime("%d/%m/%Y")

    wb = Workbook()
    ws = wb.active
    ws.title = "Duty Slips"
    build_duty_slips_sheet(
        ws, duty_slips, biz, currency, "Duty Slips Report", report_date
    )

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    today = datetime.date.today().strftime("%Y%m%d")
    response = HttpResponse(
        buf.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="duty_slips-export-{today}.xlsx"'
    )
    return response
