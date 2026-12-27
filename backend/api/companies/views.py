from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.audit.log import record
from api.models import Company, CompanyRate, DutySlip, Guest, Invoice

from .serializers import CompanySerializer


@api_view(["GET", "POST"])
def company_list(request):
    if request.method == "GET":
        companies = Company.objects.all()
        return Response(CompanySerializer(companies, many=True).data)

    serializer = CompanySerializer(data=request.data)
    if serializer.is_valid():
        with transaction.atomic():
            record("created", serializer.save())
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def company_detail(request, pk):
    try:
        company = Company.objects.get(pk=pk)
    except Company.DoesNotExist:
        return Response(
            {"error": "Company not found"}, status=status.HTTP_404_NOT_FOUND
        )

    if request.method == "GET":
        return Response(CompanySerializer(company).data)

    if request.method == "PUT":
        serializer = CompanySerializer(company, data=request.data)
        if serializer.is_valid():
            with transaction.atomic():
                record("updated", serializer.save())
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == "DELETE":
        used = (
            Invoice.objects.filter(company=company).exists()
            or DutySlip.objects.filter(company=company).exists()
        )
        if used:
            return Response(
                {"error": "Cannot delete - company is used in existing records."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        with transaction.atomic():
            for related in (
                *Guest.objects.filter(company=company),
                *CompanyRate.objects.filter(company=company),
                company,
            ):
                related.soft_delete()
            record("deleted", company)
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET", "POST"])
def company_guests(request, company_id):
    company = get_object_or_404(Company, pk=company_id)
    if request.method == "GET":
        guests = Guest.objects.filter(company=company)
        return Response([{"id": p.id, "name": p.name} for p in guests])
    name = request.data.get("name", "").strip()
    if not name:
        return Response({"name": ["This field is required."]}, status=400)
    with transaction.atomic():
        guest, created = Guest.objects.get_or_create(company=company, name=name)
        if created:
            record("created", guest)
    return Response(
        {"id": guest.id, "name": guest.name}, status=201 if created else 200
    )


@api_view(["GET", "POST"])
def company_invoice_guests(request, company_id):
    company = get_object_or_404(Company, pk=company_id)
    if request.method == "GET":
        guests = Guest.objects.filter(company=company)
        return Response([{"id": p.id, "name": p.name} for p in guests])
    name = request.data.get("name", "").strip()
    if not name:
        return Response({"name": ["This field is required."]}, status=400)
    with transaction.atomic():
        guest, created = Guest.objects.get_or_create(company=company, name=name)
        if created:
            record("created", guest)
    return Response(
        {"id": guest.id, "name": guest.name}, status=201 if created else 200
    )
