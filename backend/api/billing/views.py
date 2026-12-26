from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.audit.log import price_changes, prices, record
from api.models import AuditEntry, Car, Company, CompanyRate

from .serializers import CompanyRateSerializer


@api_view(["GET", "POST"])
def company_rates(request, company_id):
    try:
        company = Company.objects.get(pk=company_id)
    except Company.DoesNotExist:
        return Response(
            {"error": "Company not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        rates = CompanyRate.objects.filter(company=company)
        return Response(CompanyRateSerializer(rates, many=True).data)

    car_id = request.data.get("car")

    def clean(val):
        return val if val not in [None, "", "null"] else None

    defaults = {
        "base_rate": clean(request.data.get("base_rate")),
        "extra_km_rate": clean(request.data.get("extra_km_rate")),
        "extra_hr_rate": clean(request.data.get("extra_hr_rate")),
        "outstation_rate": clean(request.data.get("outstation_rate")),
    }

    with transaction.atomic():
        before = prices(
            CompanyRate.objects.filter(company=company, car_id=car_id).first()
        )
        rate, created = CompanyRate.objects.get_or_create(
            company=company, car_id=car_id, defaults=defaults
        )
        if not created:
            for field, value in defaults.items():
                setattr(rate, field, value)
            rate.save()
        rate.refresh_from_db()
        record(
            "created" if created else "updated",
            rate,
            price_changes(before, prices(rate)),
        )

    return Response(
        CompanyRateSerializer(rate).data,
        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
    )


@api_view(["DELETE"])
def delete_company_car_rate(request, company_id, car_id):
    try:
        rate = CompanyRate.objects.get(company_id=company_id, car_id=car_id)
        with transaction.atomic():
            rate.soft_delete()
            record("deleted", rate, price_changes(prices(rate), prices(None)))
        return Response(status=status.HTTP_204_NO_CONTENT)
    except CompanyRate.DoesNotExist:
        return Response({"error": "Rate not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
def car_company_rates(request, car_id):
    """Every company's own rate for one car."""
    car = get_object_or_404(Car.objects, pk=car_id)
    rates = (
        CompanyRate.objects.filter(car=car)
        .select_related("company", "car")
        .order_by("company__name", "id")
    )
    return Response(CompanyRateSerializer(rates, many=True).data)


@api_view(["GET"])
def car_price_history(request, car_id):
    """Price changes to a car and to company rates for it, newest first."""
    car = get_object_or_404(Car.objects, pk=car_id)
    # Removed rates are part of the history too
    companies = dict(
        CompanyRate.all_objects.filter(car=car).values_list("id", "company__name")
    )
    entries = (
        AuditEntry.objects.filter(
            Q(record_type="car", record_id=car.id)
            | Q(record_type="company_rate", record_id__in=companies)
        )
        .exclude(changes={})
        .order_by("-at", "-id")
    )
    return Response(
        [
            {
                "id": entry.id,
                "company_name": companies.get(entry.record_id)
                if entry.record_type == "company_rate"
                else None,
                "action": entry.action,
                "changes": entry.changes,
                "user": entry.user_name,
                "at": entry.at,
            }
            for entry in entries
        ]
    )
