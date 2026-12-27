"""Store and fetch backup files in the configured GitHub repository."""

import base64
import datetime
import json
from urllib.parse import unquote

import requests as http_requests


def _headers(biz):
    return {
        "Authorization": f"token {biz.github_token}",
        "Accept": "application/vnd.github.v3+json",
    }


def push_to_github(biz, data):
    username = biz.github_username
    repo = biz.github_repo
    filename = f"backups/{datetime.date.today()}-{datetime.datetime.now().strftime('%H%M%S')}.json"
    api_url = f"https://api.github.com/repos/{username}/{repo}/contents/{filename}"

    content = base64.b64encode(json.dumps(data, indent=2).encode("utf-8")).decode(
        "utf-8"
    )
    payload = {
        "message": f"backup: {datetime.date.today()} {datetime.datetime.now().strftime('%H:%M:%S')}",
        "content": content,
    }
    try:
        res = http_requests.put(
            api_url, headers=_headers(biz), json=payload, timeout=30
        )
    except http_requests.RequestException:
        return False
    return res.status_code in [200, 201]


def list_backups(biz):
    """The repository's backup files, newest first, or None if GitHub refused."""
    api_url = f"https://api.github.com/repos/{biz.github_username}/{biz.github_repo}/contents/backups"
    res = http_requests.get(api_url, headers=_headers(biz))
    if res.status_code != 200:
        return None
    return [
        {
            "name": f["name"],
            "path": f["path"],
            "download_url": f["download_url"],
            "size": f["size"],
        }
        for f in sorted(res.json(), key=lambda x: x["name"], reverse=True)
    ]


def is_repository_url(biz, url):
    """The token is sent with a download, so only the configured repo is allowed."""
    allowed = (
        f"https://raw.githubusercontent.com/{biz.github_username}/{biz.github_repo}/"
    )
    # ".." segments are collapsed before the request is sent, escaping the repo
    path = unquote(url.split("?")[0])
    return (
        url.lower().startswith(allowed.lower())
        and "\\" not in path
        and not any(part in (".", "..") for part in path.split("/"))
    )


def download(biz, url):
    # The view answers with a message first; this covers any other caller
    if not is_repository_url(biz, url):
        raise ValueError("Not a file in the backup repository.")
    return http_requests.get(url, headers=_headers(biz))
