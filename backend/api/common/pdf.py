"""Turn a template into a PDF document."""

from urllib.parse import urlsplit

from django.template.loader import render_to_string
from weasyprint import HTML
from weasyprint.urls import URLFetcher

# The only web hosts the templates need
PDF_FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


class DocumentURLFetcher(URLFetcher):
    """Stops a logo from making the server read local files or call other hosts."""

    def __init__(self):
        # A redirect could lead anywhere, so none are followed
        super().__init__(allow_redirects=False)

    def fetch(self, url, headers=None):
        parts = urlsplit(url)
        is_font = parts.scheme == "https" and parts.netloc in PDF_FONT_HOSTS
        if parts.scheme != "data" and not is_font:
            raise ValueError(f"Blocked in PDF: {url[:200]}")
        return super().fetch(url, headers)


def render_document(template, context, base_url):
    return HTML(
        string=render_to_string(template, context),
        base_url=base_url,
        url_fetcher=DocumentURLFetcher(),
    ).render()
