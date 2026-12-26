"""Endpoints for unfinished duty slips.

Autosaving is deliberately not written to the audit log; discarding one is.
"""

import json

from django.db import transaction
from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from api.audit.log import record
from api.models import DutySlipDraft

# A filled form is under 1 KB; notes are the only long field
MAX_SIZE = 10_000


class DraftSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="key", read_only=True)

    class Meta:
        model = DutySlipDraft
        fields = ["id", "data", "updated_at"]

    def validate_data(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Expected an object.")
        if len(json.dumps(value)) > MAX_SIZE:
            raise serializers.ValidationError("This draft is too large.")
        return value


class DraftPages(PageNumberPagination):
    page_size = 10


@api_view(["GET"])
def draft_list(request):
    pages = DraftPages()
    drafts = DutySlipDraft.objects.order_by("-updated_at", "-id")
    page = pages.paginate_queryset(drafts, request)
    return pages.get_paginated_response(DraftSerializer(page, many=True).data)


@api_view(["GET", "PUT", "DELETE"])
def draft_detail(request, key):
    if len(key) > DutySlipDraft._meta.get_field("key").max_length:
        return Response({"error": "Draft not found"}, status.HTTP_404_NOT_FOUND)
    if request.method == "PUT":
        return save_draft(key, request.data)

    draft = DutySlipDraft.objects.filter(key=key).first()
    if draft is None:
        return Response({"error": "Draft not found"}, status.HTTP_404_NOT_FOUND)
    if request.method == "GET":
        return Response(DraftSerializer(draft).data)
    with transaction.atomic():
        draft.soft_delete()
        record("deleted", draft)
    return Response(status=status.HTTP_204_NO_CONTENT)


def save_draft(key, payload):
    draft = DutySlipDraft.all_objects.filter(key=key).first()
    if draft and draft.deleted_at:
        return Response({"error": "This draft was discarded"}, status.HTTP_409_CONFLICT)
    serializer = DraftSerializer(draft, data=payload)
    serializer.is_valid(raise_exception=True)
    serializer.save(key=key)
    return Response(
        serializer.data, status.HTTP_200_OK if draft else status.HTTP_201_CREATED
    )
