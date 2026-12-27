import datetime
import json

from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.models import BusinessSettings

from .export import get_backup_data
from .github import download, is_repository_url, list_backups, push_to_github
from .restore import restore_backup


@api_view(["GET"])
def backup_database(request):
    data = get_backup_data()
    biz = BusinessSettings.objects.first()
    if biz and biz.github_token and biz.github_username and biz.github_repo:
        push_to_github(biz, data)
    response = JsonResponse(data, json_dumps_params={"indent": 2})
    response["Content-Disposition"] = (
        f'attachment; filename="dutyslip-backup-{datetime.date.today()}.json"'
    )
    return response


def _restore_response(backup):
    if not isinstance(backup, dict) or backup.get("version") not in ("1.0", "2.0"):
        return Response({"error": "Incompatible backup version."}, status=400)
    try:
        summary = restore_backup(backup)
    except Exception as e:
        return Response(
            {"error": f"Restore failed, nothing was changed: {e}"}, status=400
        )
    return Response({"message": "Restore successful.", "summary": summary})


@api_view(["POST"])
def restore_database(request):
    try:
        backup = json.loads(request.body)
    except json.JSONDecodeError:
        return Response({"error": "Invalid JSON file."}, status=400)
    return _restore_response(backup)


@api_view(["POST"])
def push_backup_github(request):
    biz = BusinessSettings.objects.first()
    if not biz or not biz.github_token:
        return Response({"error": "GitHub not configured in settings."}, status=400)

    data = get_backup_data()
    success = push_to_github(biz, data)

    if success:
        return Response({"message": "Backup pushed to GitHub successfully."})
    return Response(
        {"error": "Failed to push to GitHub. Check your token and repo name."},
        status=500,
    )


@api_view(["GET"])
def list_github_backups(request):
    biz = BusinessSettings.objects.first()
    if not biz or not biz.github_token:
        return Response({"error": "GitHub not configured."}, status=400)

    files = list_backups(biz)
    if files is None:
        return Response({"error": "Could not fetch backups from GitHub."}, status=500)
    return Response(files)


@api_view(["POST"])
def restore_from_github(request):
    biz = BusinessSettings.objects.first()
    if not biz or not biz.github_token:
        return Response({"error": "GitHub not configured."}, status=400)

    download_url = request.data.get("download_url")
    if not download_url:
        return Response({"error": "No download_url provided."}, status=400)

    download_url = str(download_url)
    if not is_repository_url(biz, download_url):
        return Response(
            {"error": "That file is not in your backup repository."}, status=400
        )

    res = download(biz, download_url)
    if res.status_code != 200:
        return Response({"error": "Could not download backup from GitHub."}, status=500)

    try:
        backup = res.json()
    except Exception:
        return Response({"error": "Invalid backup file."}, status=400)

    return _restore_response(backup)
