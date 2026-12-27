import datetime
from io import BytesIO

from django.http import HttpResponse
from openpyxl import Workbook
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.billing.calculators import compute_trip
from api.common.money import currency_symbol
from api.models import BusinessSettings, DutySlip

from .excel import build_trips_sheet
from .serializers import DutySlipSerializer
from .services import create_duty_slip, delete_duty_slip, update_duty_slip


@api_view(["GET", "POST"])
def trip_list(request):
    if request.method == "GET":
        trips = DutySlip.objects.select_related("invoice").order_by("-date")
        return Response(DutySlipSerializer(trips, many=True).data)

    serializer = DutySlipSerializer(data=request.data)
    if serializer.is_valid():
        trip = create_duty_slip(serializer)
        return Response(DutySlipSerializer(trip).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def trip_detail(request, pk):
    try:
        trip = DutySlip.objects.get(pk=pk)
    except DutySlip.DoesNotExist:
        return Response({"error": "Trip not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        return Response(DutySlipSerializer(trip).data)

    if request.method == "PUT":
        return update_response(trip, request.data)

    if request.method == "DELETE":
        return delete_response(trip)


def update_response(trip, data):
    serializer = DutySlipSerializer(trip, data=data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return Response(DutySlipSerializer(update_duty_slip(serializer)).data)


def delete_response(trip):
    delete_duty_slip(trip)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
def duplicate_trip(request, pk):
    try:
        trip = DutySlip.objects.get(pk=pk)
    except DutySlip.DoesNotExist:
        return Response({"error": "Trip not found"}, status=status.HTTP_404_NOT_FOUND)

    new_trip = DutySlip.objects.create(
        invoice=None,
        company=trip.company,
        party=trip.party,
        party_name=trip.party_name,
        trip_type=trip.trip_type,
        date=trip.date,
        car=trip.car,
        start_kms=trip.start_kms,
        end_kms=trip.end_kms,
        start_time=trip.start_time,
        end_time=trip.end_time,
        driver_bhatta=trip.driver_bhatta,
        parking=trip.parking,
        notes=trip.notes,
    )
    new_trip = compute_trip(new_trip)
    new_trip.save()
    return Response(DutySlipSerializer(new_trip).data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def download_trips_excel(request):
    qs = DutySlip.objects.select_related("car", "company", "invoice")
    ids = request.query_params.get("ids", "")
    if ids:
        id_list = [int(value) for value in ids.split(",") if value.strip().isdigit()]
        qs = qs.filter(id__in=id_list)
    else:
        party_name = request.query_params.get("party_name", "").strip()
        company = request.query_params.get("company", "").strip()
        car = request.query_params.get("car", "").strip()
        trip_type = request.query_params.get("trip_type", "").strip()
        date_from = request.query_params.get("date_from", "").strip()
        date_to = request.query_params.get("date_to", "").strip()

        if party_name:
            qs = qs.filter(party_name__icontains=party_name)
        if company:
            qs = qs.filter(company_id=company)
        if car:
            qs = qs.filter(car_id=car)
        if trip_type:
            qs = qs.filter(trip_type=trip_type)
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)

    trips = list(qs.order_by("-date", "-id"))
    biz = BusinessSettings.objects.first()
    currency = currency_symbol(biz)
    report_date = datetime.date.today().strftime("%d/%m/%Y")

    wb = Workbook()
    ws = wb.active
    ws.title = "Trips"
    build_trips_sheet(ws, trips, biz, currency, "Trips Report", report_date)

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    today = datetime.date.today().strftime("%Y%m%d")
    response = HttpResponse(
        buf.read(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="trips-export-{today}.xlsx"'
    )
    return response
