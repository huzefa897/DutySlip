"""Render an invoice as a PDF document."""

from urllib.parse import urlsplit

from django.template.loader import render_to_string
from weasyprint import HTML
from weasyprint.urls import URLFetcher


# The only web hosts invoice.html needs
PDF_FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


class InvoiceURLFetcher(URLFetcher):
    """Stops a logo from making the server read local files or call other hosts."""

    def __init__(self):
        # A redirect could lead anywhere, so none are followed
        super().__init__(allow_redirects=False)

    def fetch(self, url, headers=None):
        parts = urlsplit(url)
        is_font = parts.scheme == "https" and parts.netloc in PDF_FONT_HOSTS
        if parts.scheme != "data" and not is_font:
            raise ValueError(f"Blocked in invoice PDF: {url[:200]}")
        return super().fetch(url, headers)


def build_invoice_html(
    invoice, duty_slips, biz, currency, invoice_ref, logo_url, today, request_base_url
):
    html_string = render_to_string(
        "invoice.html",
        {
            "invoice": invoice,
            "duty_slips": duty_slips,
            "settings": biz,
            "currency": currency,
            "invoice_ref": invoice_ref,
            "logo_url": logo_url,
            "today": today,
        },
    )
    return HTML(
        string=html_string,
        base_url=request_base_url,
        url_fetcher=InvoiceURLFetcher(),
    ).render()
