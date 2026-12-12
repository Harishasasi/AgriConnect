from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill(start_color="1B5E20", end_color="1B5E20", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type="solid")
PASS_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
FAIL_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
SKIP_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
TOTAL_FILL = PatternFill(start_color="F1F8E9", end_color="F1F8E9", fill_type="solid")

HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1B5E20")
BOLD_FONT = Font(name="Calibri", size=11, bold=True, color="111827")
REGULAR_FONT = Font(name="Calibri", size=10, color="1F2937")
PASS_FONT = Font(name="Calibri", size=10, bold=True, color="166534")
FAIL_FONT = Font(name="Calibri", size=10, bold=True, color="991B1B")
SKIP_FONT = Font(name="Calibri", size=10, bold=True, color="92400E")

THIN_BORDER = Border(
    left=Side(style="thin", color="D1D5DB"),
    right=Side(style="thin", color="D1D5DB"),
    top=Side(style="thin", color="D1D5DB"),
    bottom=Side(style="thin", color="D1D5DB"),
)


@dataclass
class TestResultRecord:
    test_case_id: str
    suite: str
    module: str
    test_name: str
    target: str
    status: str
    duration_ms: float
    details: str
    executed_at: str


def _apply_column_widths(ws, max_width: int = 58) -> None:
    for col_cells in ws.columns:
        col_idx = col_cells[0].column
        longest = 0
        for cell in col_cells:
            value = "" if cell.value is None else str(cell.value)
            first_line = value.splitlines()[0] if value else ""
            if len(first_line) > longest:
                longest = len(first_line)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(longest + 4, 12), max_width)


def _style_status_cell(cell, status_value: str) -> None:
    normalized = (status_value or "").upper()
    cell.alignment = Alignment(horizontal="center", vertical="center")
    if normalized == "PASS":
        cell.fill = PASS_FILL
        cell.font = PASS_FONT
    elif normalized == "FAIL":
        cell.fill = FAIL_FILL
        cell.font = FAIL_FONT
    else:
        cell.fill = SKIP_FILL
        cell.font = SKIP_FONT


def write_suite_excel_report(
    output_path: str | Path,
    suite_name: str,
    records: Iterable[TestResultRecord],
) -> Path:
    """Write a formatted Excel (.xlsx) report containing Summary and Test Results tabs."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows: List[TestResultRecord] = list(records)

    total = len(rows)
    passed = sum(1 for r in rows if r.status == "PASS")
    failed = sum(1 for r in rows if r.status == "FAIL")
    skipped = sum(1 for r in rows if r.status == "SKIP")
    total_duration_s = round(sum(r.duration_ms for r in rows) / 1000.0, 3)
    pass_rate = f"{(passed / total * 100.0):.2f}%" if total else "0.00%"
    overall_status = "PASS" if total > 0 and failed == 0 and skipped == 0 else "FAIL"

    wb = Workbook()

    # Sheet 1: Summary
    ws_summary = wb.active
    ws_summary.title = "Summary"
    ws_summary["A1"] = f"AgriConnect Test Report — {suite_name}"
    ws_summary["A1"].font = TITLE_FONT

    summary_rows = [
        ("Suite Name", suite_name),
        ("Generated At (UTC)", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")),
        ("Total Test Cases", total),
        ("Passed", passed),
        ("Failed", failed),
        ("Skipped", skipped),
        ("Pass Rate", pass_rate),
        ("Total Duration (s)", total_duration_s),
        ("Overall Status", overall_status),
    ]

    ws_summary["A3"] = "Metric"
    ws_summary["B3"] = "Value"
    for col in ("A3", "B3"):
        ws_summary[col].fill = HEADER_FILL
        ws_summary[col].font = HEADER_FONT
        ws_summary[col].border = THIN_BORDER

    for idx, (metric, val) in enumerate(summary_rows, start=4):
        c_metric = ws_summary.cell(row=idx, column=1, value=metric)
        c_val = ws_summary.cell(row=idx, column=2, value=val)
        c_metric.font = BOLD_FONT
        c_metric.fill = SUBHEADER_FILL
        c_metric.border = THIN_BORDER
        c_val.font = REGULAR_FONT
        c_val.border = THIN_BORDER
        if metric == "Overall Status":
            _style_status_cell(c_val, str(val))

    _apply_column_widths(ws_summary)

    # Sheet 2: Test Results
    ws_results = wb.create_sheet(title="Test Results")
    headers = [
        "Test Case ID",
        "Suite",
        "Module",
        "Test Name",
        "Target / Scope",
        "Status",
        "Duration (ms)",
        "Details",
        "Executed At (UTC)",
    ]
    ws_results.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws_results.cell(row=1, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    for row_idx, rec in enumerate(rows, start=2):
        values = [
            rec.test_case_id,
            rec.suite,
            rec.module,
            rec.test_name,
            rec.target,
            rec.status,
            round(rec.duration_ms, 2),
            rec.details,
            rec.executed_at,
        ]
        for col_idx, val in enumerate(values, start=1):
            cell = ws_results.cell(row=row_idx, column=col_idx, value=val)
            cell.font = REGULAR_FONT
            cell.border = THIN_BORDER
            if col_idx == 6:
                _style_status_cell(cell, str(val))
            elif col_idx == 7:
                cell.alignment = Alignment(horizontal="right", vertical="center")

    ws_results.freeze_panes = "A2"
    ws_results.auto_filter.ref = f"A1:I{max(len(rows) + 1, 1)}"
    _apply_column_widths(ws_results)

    wb.save(out)
    return out
