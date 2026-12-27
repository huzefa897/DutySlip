from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.audit.log import price_changes, prices, record
from api.models import Car, CompanyRate, DutySlip

from .serializers import CarSerializer


@api_view(["GET", "POST"])
def car_list(request):
    if request.method == "GET":
        cars = Car.objects.all()
        return Response(CarSerializer(cars, many=True).data)

    serializer = CarSerializer(data=request.data)
    if serializer.is_valid():
        with transaction.atomic():
            car = serializer.save()
            car.refresh_from_db()
            record("created", car, price_changes(prices(None), prices(car)))
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def car_detail(request, pk):
    try:
        car = Car.objects.get(pk=pk)
    except Car.DoesNotExist:
        return Response({"error": "Car not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        return Response(CarSerializer(car).data)

    if request.method == "PUT":
        before = prices(car)
        serializer = CarSerializer(car, data=request.data)
        if serializer.is_valid():
            with transaction.atomic():
                car = serializer.save()
                car.refresh_from_db()
                record("updated", car, price_changes(before, prices(car)))
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == "DELETE":
        if DutySlip.objects.filter(car=car).exists():
            return Response(
                {"error": "Cannot delete - car is used on duty slips."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        with transaction.atomic():
            for rate in CompanyRate.objects.filter(car=car):
                rate.soft_delete()
            car.soft_delete()
            record("deleted", car)
        return Response(status=status.HTTP_204_NO_CONTENT)
