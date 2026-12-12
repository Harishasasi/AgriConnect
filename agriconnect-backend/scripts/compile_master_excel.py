from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


HEADER_FILL = PatternFill(start_color="1B5E20", end_color="1B5E20", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="E8F5E9", end_color="E8F5E9", fill_type="solid")
TOTAL_FILL = PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid")
PASS_FILL = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
FAIL_FILL = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
SKIP_FILL = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")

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

EXPECTED_SUITE_ORDER = [
    ("selenium-web-report.xlsx", "Selenium Web Tests"),
    ("appium-android-report.xlsx", "Appium Android Tests"),
    ("unit-test-report.xlsx", "Unit API Tests"),
    ("validation-test-report.xlsx", "Validation Tests"),
    ("deployment-test-report.xlsx", "Deployment Status Tests"),
    ("load-test-report.xlsx", "Load Performance Tests"),
    ("vulnerability-test-report.xlsx", "Vulnerability Tests"),
    ("full-e2e-report.xlsx", "Full E2E Tests"),
]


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


def _auto_fit_columns(ws, max_width: int = 56) -> None:
    for col_cells in ws.columns:
        col_idx = col_cells[0].column
        longest = 0
        for cell in col_cells:
            val = "" if cell.value is None else str(cell.value)
            first_line = val.splitlines()[0] if val else ""
            longest = max(longest, len(first_line))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(longest + 4, 12), max_width)


def _discover_suite_reports(input_dir: Path, output_path: Path) -> List[Tuple[str, Path]]:
    found_by_name: Dict[str, Path] = {}
    for file_path in input_dir.rglob("*.xlsx"):
        if file_path.resolve() == output_path.resolve():
            continue
        found_by_name[file_path.name] = file_path

    ordered: List[Tuple[str, Path]] = []
    for filename, label in EXPECTED_SUITE_ORDER:
        if filename in found_by_name:
            ordered.append((label, found_by_name.pop(filename)))

    for leftover_name in sorted(found_by_name):
        ordered.append((Path(leftover_name).stem, found_by_name[leftover_name]))

    return ordered


def compile_master_excel(
    input_dir: Path,
    output_path: Path,
    expected_per_suite: int = 500,
    strict: bool = False,
    markdown_summary_path: Path | None = None,
) -> Dict[str, int]:
    suite_files = _discover_suite_reports(input_dir, output_path)
    if not suite_files:
        raise FileNotFoundError(f"No .xlsx suite reports found under {input_dir}")

    master_wb = Workbook()
    ws_master = master_wb.active
    ws_master.title = "Master Summary"
    ws_master["A1"] = "AgriConnect E2E CI — Master Excel Test Report"
    ws_master["A1"].font = TITLE_FONT
    ws_master["A2"] = f"Compiled At: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"
    ws_master["A2"].font = REGULAR_FONT

    summary_headers = [
        "#",
        "Test Suite",
        "Source File",
        "Total Cases",
        "Passed",
        "Failed",
        "Skipped",
        "Pass Rate",
        "Duration (s)",
        "Status",
    ]
    header_row = 4
    for col_idx, text in enumerate(summary_headers, start=1):
        cell = ws_master.cell(row=header_row, column=col_idx, value=text)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    grand_total = 0
    grand_passed = 0
    grand_failed = 0
    grand_skipped = 0
    grand_duration_s = 0.0
    md_lines = [
        "## 📊 AgriConnect Master E2E Excel Test Report",
        "",
        "| # | Test Suite | Total | Passed | Failed | Skipped | Pass Rate | Duration (s) | Status |",
        "|---:|---|---:|---:|---:|---:|---:|---:|:---:|",
    ]

    for suite_idx, (default_label, report_path) in enumerate(suite_files, start=1):
        wb_in = load_workbook(report_path, read_only=True, data_only=True)
        ws_in_results = wb_in["Test Results"] if "Test Results" in wb_in.sheetnames else wb_in.active

        all_rows = list(ws_in_results.iter_rows(values_only=True))
        wb_in.close()
        if not all_rows:
            continue

        in_headers = list(all_rows[0])
        data_rows = [list(r) for r in all_rows[1:] if any(v is not None for v in r)]

        suite_label = str(data_rows[0][1]) if data_rows and len(data_rows[0]) > 1 and data_rows[0][1] else default_label
        total = len(data_rows)
        passed = sum(1 for r in data_rows if len(r) > 5 and str(r[5]).upper() == "PASS")
        failed = sum(1 for r in data_rows if len(r) > 5 and str(r[5]).upper() == "FAIL")
        skipped = sum(1 for r in data_rows if len(r) > 5 and str(r[5]).upper() == "SKIP")
        dur_s = round(sum(float(r[6] or 0.0) for r in data_rows if len(r) > 6) / 1000.0, 3)
        pass_rate = f"{(passed / total * 100.0):.2f}%" if total else "0.00%"
        status_label = "PASS" if total >= expected_per_suite and failed == 0 and skipped == 0 else "FAIL"

        grand_total += total
        grand_passed += passed
        grand_failed += failed
        grand_skipped += skipped
        grand_duration_s += dur_s

        # Record row in Master Summary
        r_idx = header_row + suite_idx
        row_vals = [
            suite_idx,
            suite_label,
            report_path.name,
            total,
            passed,
            failed,
            skipped,
            pass_rate,
            dur_s,
            status_label,
        ]
        for c_idx, val in enumerate(row_vals, start=1):
            c = ws_master.cell(row=r_idx, column=c_idx, value=val)
            c.font = REGULAR_FONT
            c.border = THIN_BORDER
            if c_idx in (1, 4, 5, 6, 7, 8, 9):
                c.alignment = Alignment(horizontal="right" if c_idx > 1 else "center", vertical="center")
            if c_idx == 10:
                _style_status_cell(c, status_label)

        md_lines.append(
            f"| {suite_idx} | {suite_label} | {total} | {passed} | {failed} | {skipped} | {pass_rate} | {dur_s:.2f} | {status_label} |"
        )

        # Copy full detail tab into Master workbook (Excel limits sheet titles to 31 chars)
        tab_title = suite_label[:31]
        ws_tab = master_wb.create_sheet(title=tab_title)
        for col_idx, h in enumerate(in_headers, start=1):
            hc = ws_tab.cell(row=1, column=col_idx, value=h)
            hc.fill = HEADER_FILL
            hc.font = HEADER_FONT
            hc.alignment = Alignment(horizontal="center", vertical="center")
            hc.border = THIN_BORDER

        for detail_idx, r in enumerate(data_rows, start=2):
            for col_idx, val in enumerate(r, start=1):
                dc = ws_tab.cell(row=detail_idx, column=col_idx, value=val)
                dc.font = REGULAR_FONT
                dc.border = THIN_BORDER
                if col_idx == 6:
                    _style_status_cell(dc, str(val))

        ws_tab.freeze_panes = "A2"
        last_col_letter = get_column_letter(len(in_headers))
        ws_tab.auto_filter.ref = f"A1:{last_col_letter}{max(len(data_rows) + 1, 1)}"
        _auto_fit_columns(ws_tab)

    # Grand totals row
    totals_row_idx = header_row + len(suite_files) + 1
    grand_rate = f"{(grand_passed / grand_total * 100.0):.2f}%" if grand_total else "0.00%"
    grand_status = "PASS" if grand_total > 0 and grand_failed == 0 and grand_skipped == 0 else "FAIL"
    totals_vals = [
        "",
        "ALL SUITES TOTAL",
        f"{len(suite_files)} workbooks",
        grand_total,
        grand_passed,
        grand_failed,
        grand_skipped,
        grand_rate,
        round(grand_duration_s, 3),
        grand_status,
    ]
    for c_idx, val in enumerate(totals_vals, start=1):
        c = ws_master.cell(row=totals_row_idx, column=c_idx, value=val)
        c.fill = TOTAL_FILL
        c.font = BOLD_FONT
        c.border = THIN_BORDER
        if c_idx == 10:
            _style_status_cell(c, grand_status)

    ws_master.freeze_panes = "A5"
    _auto_fit_columns(ws_master)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    master_wb.save(output_path)

    md_lines.append(
        f"| — | **TOTAL ({len(suite_files)} Suites)** | **{grand_total}** | **{grand_passed}** | **{grand_failed}** | **{grand_skipped}** | **{grand_rate}** | **{grand_duration_s:.2f}** | **{grand_status}** |"
    )
    if markdown_summary_path is not None:
        markdown_summary_path.parent.mkdir(parents=True, exist_ok=True)
        with markdown_summary_path.open("a", encoding="utf-8") as fh:
            fh.write("\n".join(md_lines) + "\n")

    if strict:
        if len(suite_files) < len(EXPECTED_SUITE_ORDER):
            raise SystemExit(
                f"Expected {len(EXPECTED_SUITE_ORDER)} suite reports, found {len(suite_files)}."
            )
        if grand_total < len(EXPECTED_SUITE_ORDER) * expected_per_suite:
            raise SystemExit(
                f"Expected at least {len(EXPECTED_SUITE_ORDER) * expected_per_suite} cases, got {grand_total}."
            )
        if grand_failed > 0 or grand_skipped > 0:
            raise SystemExit(
                f"Test failures detected: failed={grand_failed}, skipped={grand_skipped}."
            )

    return {
        "suites": len(suite_files),
        "total": grand_total,
        "passed": grand_passed,
        "failed": grand_failed,
        "skipped": grand_skipped,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile AgriConnect Excel test reports into Master Excel workbook.")
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--expected-per-suite", type=int, default=500)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--markdown-summary", type=Path, default=None)
    args = parser.parse_args()

    stats = compile_master_excel(
        input_dir=args.input_dir,
        output_path=args.output,
        expected_per_suite=args.expected_per_suite,
        strict=args.strict,
        markdown_summary_path=args.markdown_summary,
    )
    print(f"Master Excel compiled: {args.output} -> {stats}")


if __name__ == "__main__":
    main()
