from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.audit.log import record
from api.models import Company, CompanyRate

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
        rate, created = CompanyRate.objects.get_or_create(
            company=company, car_id=car_id, defaults=defaults
        )
        if not created:
            for field, value in defaults.items():
                setattr(rate, field, value)
            rate.save()
        record("created" if created else "updated", rate)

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
            record("deleted", rate)
        return Response(status=status.HTTP_204_NO_CONTENT)
    except CompanyRate.DoesNotExist:
        return Response({"error": "Rate not found"}, status=status.HTTP_404_NOT_FOUND)
