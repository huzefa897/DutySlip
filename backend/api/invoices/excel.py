"""The invoice workbook layout."""

import base64
from io import BytesIO

from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.page import PageMargins

from api.billing.calculators import display_hours
from api.billing.rates import resolve_effective_rates
from api.common.money import amount_to_words


def build_invoice_sheet(ws, invoice, duty_slips, biz, currency, invoice_ref):
    """Populate ws with the full invoice layout (header, table, totals, signature)."""
    LAST_COL = "M"
    N_COLS = 13
    DARK_FILL = PatternFill("solid", fgColor="1A1A2E")
    STRIPE_FILL = PatternFill("solid", fgColor="F5F5F5")
    WHITE_FILL = PatternFill("solid", fgColor="FFFFFF")
    CENTER = Alignment(horizontal="center", vertical="center")
    LEFT_AL = Alignment(horizontal="left", vertical="center")
    RIGHT_AL = Alignment(horizontal="right", vertical="center")
    GRAY_FONT = Font(size=10, color="555555")
    CURRENCY_FMT = "#,##0.00"
    NUM_FMT = "#,##0.00"

    def _thin_border():
        t = Side(style="thin")
        return Border(left=t, right=t, top=t, bottom=t)

    def _bottom_only():
        return Border(bottom=Side(style="thin"))

    def set_merged(
        cell_range, value, font=None, align=None, fill=None, border=None, fmt=None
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

    def write_data_cell(row, col, value, fmt=None, row_fill=None):
        cell = ws.cell(row=row, column=col, value=value)
        cell.border = _thin_border()
        cell.alignment = LEFT_AL if col <= 2 else RIGHT_AL
        if fmt:
            cell.number_format = fmt
        if row_fill:
            cell.fill = row_fill

    # ── Section 1: Company Header ────────────────────────────────
    ws.row_dimensions[1].height = 4

    has_logo = False
    if biz and biz.logo and biz.logo.startswith("data:"):
        try:
            _, b64data = biz.logo.split(",", 1)
            img_bytes = base64.b64decode(b64data)
            img = XLImage(BytesIO(img_bytes))
            img.height = 110
            img.width = 110
            ws.add_image(img, "A2")
            ws.row_dimensions[2].height = 84
            has_logo = True
        except Exception:
            pass
    if not has_logo:
        ws.row_dimensions[2].height = 4

    set_merged(
        f"A3:{LAST_COL}3",
        biz.name if biz else "",
        font=Font(bold=True, size=18),
        align=CENTER,
    )
    ws.row_dimensions[3].height = 30

    set_merged(
        f"A4:{LAST_COL}4", biz.address if biz else "", font=GRAY_FONT, align=CENTER
    )
    ws.row_dimensions[4].height = 14

    set_merged(
        f"A5:{LAST_COL}5", biz.phone if biz else "", font=GRAY_FONT, align=CENTER
    )
    ws.row_dimensions[5].height = 14

    set_merged(
        f"A6:{LAST_COL}6",
        f"ABN: {biz.abn}" if biz and biz.abn else "",
        font=GRAY_FONT,
        align=CENTER,
    )
    ws.row_dimensions[6].height = 14

    for col in range(1, N_COLS + 1):
        ws.cell(row=7, column=col).border = _bottom_only()
    ws.row_dimensions[7].height = 4
    ws.row_dimensions[8].height = 10

    # ── Section 2: Customer + Invoice Meta (rows 9–11) ───────────
    set_merged("A9:F9", "To:", font=Font(bold=True, size=10), align=LEFT_AL)
    set_merged(
        "H9:M9",
        f"Invoice #: {invoice_ref}",
        font=Font(bold=True, size=10),
        align=RIGHT_AL,
    )

    set_merged(
        "A10:F10", invoice.company_name, font=Font(bold=True, size=11), align=LEFT_AL
    )
    set_merged(
        "H10:M10",
        f"Date: {invoice.created_at.strftime('%d/%m/%Y')}",
        font=Font(size=10),
        align=RIGHT_AL,
    )

    if invoice.company_abn:
        set_merged(
            "A11:F11", f"ABN: {invoice.company_abn}", font=GRAY_FONT, align=LEFT_AL
        )
    set_merged(
        "H11:M11",
        f"Payment: {invoice.payment_status.capitalize()}",
        font=Font(size=10),
        align=RIGHT_AL,
    )

    ws.row_dimensions[12].height = 8

    # ── Section 3: Guest Name Row (row 13) ───────────────────────
    set_merged(
        "A13:M13",
        f"Guest Name: {invoice.guest_name}",
        font=Font(bold=True, size=10),
        align=LEFT_AL,
    )

    ws.row_dimensions[14].height = 8

    # ── Section 4: Duty Slip Table ─────────────────────────────────────
    TABLE_ROW = 15
    HEADERS = [
        "Date",
        "Car",
        "Start KMs",
        "End KMs",
        "Total KMs",
        "Extra KMs",
        "Total Hrs",
        "Extra Hrs Amt",
        "Extra KMs Amt",
        "Driver Bhatta",
        "Basic Rate",
        "Parking",
        "Amount",
    ]
    for col, hdr in enumerate(HEADERS, start=1):
        cell = ws.cell(row=TABLE_ROW, column=col)
        cell.value = hdr
        cell.font = Font(bold=True, color="FFFFFF", size=9)
        cell.fill = DARK_FILL
        cell.alignment = CENTER
        cell.border = _thin_border()
    ws.row_dimensions[TABLE_ROW].height = 18

    data_row = TABLE_ROW + 1
    for idx, duty_slip in enumerate(duty_slips):
        base_rate = duty_slip.base_rate
        if base_rate is None:
            base_rate = resolve_effective_rates(duty_slip)[0]
        total_hrs = display_hours(duty_slip)
        row_fill = STRIPE_FILL if idx % 2 == 1 else None

        write_data_cell(
            data_row, 1, duty_slip.date.strftime("%d/%m/%Y"), None, row_fill
        )
        write_data_cell(data_row, 2, duty_slip.car_name, None, row_fill)
        write_data_cell(data_row, 3, float(duty_slip.start_kms), NUM_FMT, row_fill)
        write_data_cell(data_row, 4, float(duty_slip.end_kms), NUM_FMT, row_fill)
        write_data_cell(data_row, 5, float(duty_slip.total_kms), NUM_FMT, row_fill)
        write_data_cell(data_row, 6, float(duty_slip.extra_kms), NUM_FMT, row_fill)
        write_data_cell(data_row, 7, float(total_hrs), NUM_FMT, row_fill)
        write_data_cell(
            data_row, 8, float(duty_slip.extra_hrs_amount), CURRENCY_FMT, row_fill
        )
        write_data_cell(
            data_row, 9, float(duty_slip.extra_kms_amount), CURRENCY_FMT, row_fill
        )
        write_data_cell(
            data_row, 10, float(duty_slip.driver_bhatta), CURRENCY_FMT, row_fill
        )
        write_data_cell(data_row, 11, float(base_rate), CURRENCY_FMT, row_fill)
        write_data_cell(data_row, 12, float(duty_slip.parking), CURRENCY_FMT, row_fill)
        write_data_cell(data_row, 13, float(duty_slip.amount), CURRENCY_FMT, row_fill)
        ws.row_dimensions[data_row].height = 16
        data_row += 1

    last_data_row = data_row - 1

    # ── Section 5: Grand Total ────────────────────────────────────
    ws.row_dimensions[last_data_row + 1].height = 6
    total_row = last_data_row + 2

    set_merged(
        f"A{total_row}:F{total_row}",
        amount_to_words(invoice.total),
        font=Font(italic=True, size=10),
        align=LEFT_AL,
    )
    ws.row_dimensions[total_row].height = 22

    m_side = Side(style="medium")
    for c in range(8, N_COLS + 1):
        cell = ws.cell(row=total_row, column=c)
        cell.fill = WHITE_FILL
        cell.border = Border(
            left=m_side if c == 8 else None,
            right=m_side if c == N_COLS else None,
            top=m_side,
            bottom=m_side,
        )
    ws.merge_cells(f"H{total_row}:{LAST_COL}{total_row}")
    gt_cell = ws[f"H{total_row}"]
    gt_cell.value = f"Total: {currency}{float(invoice.total):,.2f}"
    gt_cell.font = Font(bold=True, size=13)
    gt_cell.alignment = RIGHT_AL

    # ── Section 6: Signature ──────────────────────────────────────
    ws.row_dimensions[total_row + 1].height = 8
    ws.row_dimensions[total_row + 2].height = 8
    sig_row = total_row + 3

    set_merged(
        f"H{sig_row}:{LAST_COL}{sig_row}",
        f"For {biz.name if biz else ''}",
        font=Font(bold=True, size=10),
        align=RIGHT_AL,
    )

    for gap in range(1, 4):
        ws.row_dimensions[sig_row + gap].height = 18

    prop_row = sig_row + 4
    set_merged(
        f"H{prop_row}:{LAST_COL}{prop_row}",
        "(Proprietor)",
        font=Font(size=10),
        align=RIGHT_AL,
    )

    last_row = prop_row

    # ── Column widths + hide unused area ─────────────────────────
    col_widths = [12, 18, 11, 11, 11, 10, 10, 13, 13, 13, 12, 10, 14]
    for i, w in enumerate(col_widths, start=1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w

    ws.sheet_view.showGridLines = False
    for i in range(N_COLS + 1, N_COLS + 50):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].hidden = True
    for r in range(last_row + 1, last_row + 60):
        ws.row_dimensions[r].hidden = True

    # ── Print setup (A4 landscape) ────────────────────────────────
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 9  # A4
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_area = f"A1:{LAST_COL}{last_row}"
    ws.page_margins = PageMargins(left=0.5, right=0.5, top=0.75, bottom=0.75)
