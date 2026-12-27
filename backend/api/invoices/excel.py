"""The invoice workbook layout."""

from functools import partial

from openpyxl.styles import Border, Font, Side
from openpyxl.worksheet.page import PageMargins

from api.billing.calculators import display_hours, shown_rate
from api.common.money import amount_to_words
from api.common import spreadsheet as sheet
from api.common.spreadsheet import (
    CENTER,
    CURRENCY_FMT,
    DARK_FILL,
    GRAY_FONT,
    LEFT_AL,
    NUM_FMT,
    RIGHT_AL,
    STRIPE_FILL,
    WHITE_FILL,
    bottom_only,
    thin_border,
)


def build_invoice_sheet(ws, invoice, duty_slips, biz, currency, invoice_ref):
    """Populate ws with the full invoice layout (header, table, totals, signature)."""
    LAST_COL = "M"
    N_COLS = 13

    set_merged = partial(sheet.set_merged, ws)
    write_data_cell = partial(sheet.write_data_cell, ws, text_columns=2)

    # ── Section 1: Company Header ────────────────────────────────
    ws.row_dimensions[1].height = 4

    has_logo = sheet.add_logo(ws, biz, 110, 84)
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
        ws.cell(row=7, column=col).border = bottom_only()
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
        cell.border = thin_border()
    ws.row_dimensions[TABLE_ROW].height = 18

    data_row = TABLE_ROW + 1
    for idx, duty_slip in enumerate(duty_slips):
        base_rate = shown_rate(duty_slip)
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
