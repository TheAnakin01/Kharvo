"""Builds the .xlsx for /upload: Transactions, Monthly totals, Needs review."""
from collections import defaultdict
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER_FONT = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="305496")
MONEY = "#,##0.00"


def _header(ws, titles, widths):
    ws.append(titles)
    for i, width in enumerate(widths, start=1):
        cell = ws.cell(row=1, column=i)
        cell.font, cell.fill = HEADER_FONT, HEADER_FILL
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"


def build_workbook(rows):
    """rows: list of (sms text, TransactionRecord). Returns the .xlsx as bytes."""
    wb = Workbook()
    tx = wb.active
    tx.title = "Transactions"
    _header(tx, ["Date", "Amount (INR)", "Debit/Credit", "Merchant", "Category", "Payment method",
                 "Source", "Needs review"], [12, 14, 13, 24, 18, 15, 9, 13])
    review = wb.create_sheet("Needs review")
    _header(review, ["SMS text", "Reason"], [100, 40])
    totals = defaultdict(lambda: {"debit": 0.0, "credit": 0.0, "count": 0})

    for text, rec in rows:
        if rec.needs_review:
            reason = "amount or direction not found in text" if rec.is_transaction else "could not be read"
            review.append([text, reason])
        if not rec.is_transaction:
            continue
        tx.append([rec.date, float(rec.amount), rec.direction.value, rec.merchant, rec.category.value,
                   rec.payment_method.value, rec.source.value, "yes" if rec.needs_review else ""])
        tx.cell(row=tx.max_row, column=1).number_format = "yyyy-mm-dd"
        tx.cell(row=tx.max_row, column=2).number_format = MONEY
        if rec.needs_review:
            continue
        month = rec.date.strftime("%Y-%m") if rec.date else "unknown"
        bucket = totals[(month, rec.category.value)]
        bucket[rec.direction.value] += float(rec.amount)
        bucket["count"] += 1

    monthly = wb.create_sheet("Monthly totals", 1)
    _header(monthly, ["Month", "Category", "Debit total", "Credit total", "Transactions"], [10, 18, 14, 14, 13])
    for (month, category), b in sorted(totals.items()):
        monthly.append([month, category, round(b["debit"], 2), round(b["credit"], 2), b["count"]])
        for col in (3, 4):
            monthly.cell(row=monthly.max_row, column=col).number_format = MONEY

    out = BytesIO()
    wb.save(out)
    return out.getvalue()
