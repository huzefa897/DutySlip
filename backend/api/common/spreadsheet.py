"""The look shared by the Excel exports: fills, borders and cell writers."""

import base64
from io import BytesIO

from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

DARK_FILL = PatternFill("solid", fgColor="1A1A2E")
STRIPE_FILL = PatternFill("solid", fgColor="F5F5F5")
WHITE_FILL = PatternFill("solid", fgColor="FFFFFF")
CENTER = Alignment(horizontal="center", vertical="center")
LEFT_AL = Alignment(horizontal="left", vertical="center")
RIGHT_AL = Alignment(horizontal="right", vertical="center")
GRAY_FONT = Font(size=10, color="555555")
CURRENCY_FMT = "#,##0.00"
NUM_FMT = "#,##0.00"


def thin_border():
    t = Side(style="thin")
    return Border(left=t, right=t, top=t, bottom=t)


def bottom_only():
    return Border(bottom=Side(style="thin"))


def set_merged(
    ws, cell_range, value, font=None, align=None, fill=None, border=None, fmt=None
):
    ws.merge_cells(cell_range)
    cell = ws[cell_range.split(":")[0]]
    cell.value = value
    if font:
        cell.font = font
    if align:
        cell.alignment = align
    if fill:
        cell.fill = fill
    if border:
        cell.border = border
    if fmt:
        cell.number_format = fmt


def write_data_cell(ws, row, col, value, fmt=None, row_fill=None, *, text_columns):
    """A bordered table cell; the first text_columns are aligned left."""
    cell = ws.cell(row=row, column=col, value=value)
    cell.border = thin_border()
    cell.alignment = LEFT_AL if col <= text_columns else RIGHT_AL
    if fmt:
        cell.number_format = fmt
    if row_fill:
        cell.fill = row_fill


def add_logo(ws, business, size, row_height):
    """Put an embedded logo at A2. False if there is none or it can't be read."""
    logo = business.logo if business else None
    if not (logo and logo.startswith("data:")):
        return False
    try:
        image = XLImage(BytesIO(base64.b64decode(logo.split(",", 1)[1])))
        image.height = image.width = size
        ws.add_image(image, "A2")
        ws.row_dimensions[2].height = row_height
    except Exception:
        return False
    return True
