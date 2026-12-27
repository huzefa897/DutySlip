"""Read the values out of generated documents."""

from io import BytesIO
from unittest import mock

from openpyxl import load_workbook


def workbook(response):
    return load_workbook(BytesIO(response.content))


def table_rows(sheet, header="Date"):
    """The table under the header row, as one dict per row."""
    rows = sheet.iter_rows(values_only=True)
    names = next(row for row in rows if row[0] == header)
    result = []
    for row in rows:
        if row[0] is None:
            return result
        result.append(dict(zip(names, row)))
    return result


def cell_texts(sheet):
    return [
        cell
        for row in sheet.iter_rows(values_only=True)
        for cell in row
        if isinstance(cell, str)
    ]


def pdf_html(client, url):
    """The HTML handed to the PDF renderer, which is not run."""
    with mock.patch("api.invoices.pdf.HTML") as renderer:
        renderer.return_value.render.return_value.write_pdf.return_value = b"%PDF"
        response = client.get(url)
    # Not an assert, which optimised Python would skip
    if response.status_code != 200:
        raise AssertionError(response.status_code)
    return renderer.call_args.kwargs["string"]
