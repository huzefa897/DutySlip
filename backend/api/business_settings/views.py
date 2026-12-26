import base64

from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.audit.log import record
from api.models import BusinessSettings

from .serializers import BusinessSettingsSerializer


@api_view(["GET", "PATCH"])
def business_settings(request):
    settings_obj = BusinessSettings.objects.first()
    if not settings_obj:
        return Response({"error": "Business settings not configured"}, status=404)

    if request.method == "GET":
        return Response(BusinessSettingsSerializer(settings_obj).data)

    logo_file = request.FILES.get("logo")
    data = request.data.dict() if hasattr(request.data, "dict") else dict(request.data)
    data.pop("logo", None)

    serializer = BusinessSettingsSerializer(settings_obj, data=data, partial=True)
    if serializer.is_valid():
        with transaction.atomic():
            obj = serializer.save()
            if logo_file:
                mime = logo_file.content_type or "image/png"
                encoded = base64.b64encode(logo_file.read()).decode("utf-8")
                obj.logo = f"data:{mime};base64,{encoded}"
                obj.save(update_fields=["logo"])
            record("updated", obj)
        return Response(BusinessSettingsSerializer(obj).data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
