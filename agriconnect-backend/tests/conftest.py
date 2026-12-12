import os
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import pytest

from tests.e2e_suites.excel_reporter import TestResultRecord, write_suite_excel_report


_COLLECTED_RECORDS: List[TestResultRecord] = []


def pytest_addoption(parser):
    group = parser.getgroup("agriconnect-excel", "AgriConnect Excel reporting options")
    group.addoption(
        "--excel-report",
        action="store",
        default=os.getenv("EXCEL_REPORT_PATH", ""),
        help="Path to write an Excel (.xlsx) test execution report.",
    )
    group.addoption(
        "--suite-name",
        action="store",
        default=os.getenv("EXCEL_SUITE_NAME", "AgriConnect Test Suite"),
        help="Human-readable suite name recorded in the Excel report.",
    )


def pytest_sessionstart(session):
    _COLLECTED_RECORDS.clear()


def _extract_target(item) -> str:
    nodeid = item.nodeid
    if "[" in nodeid and nodeid.endswith("]"):
        return nodeid.split("[", 1)[1][:-1]
    return item.name


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    # Record once per test item: normally on "call", or on setup error/skip
    if rep.when == "call" or (rep.when == "setup" and rep.outcome in ("failed", "skipped")):
        report_path = item.config.getoption("--excel-report")
        if not report_path:
            return

        suite_name = item.config.getoption("--suite-name")
        if rep.passed:
            status = "PASS"
            details = (getattr(item.function, "__doc__", None) or "").strip() or "Assertion passed"
        elif rep.skipped:
            status = "SKIP"
            details = str(rep.longrepr)
        else:
            status = "FAIL"
            details = str(rep.longrepr)[:500]

        idx = len(_COLLECTED_RECORDS) + 1
        _COLLECTED_RECORDS.append(
            TestResultRecord(
                test_case_id=f"TC-{idx:03d}",
                suite=suite_name,
                module=Path(str(item.fspath)).name,
                test_name=item.originalname or item.name,
                target=_extract_target(item),
                status=status,
                duration_ms=float(getattr(rep, "duration", 0.0) * 1000.0),
                details=details.replace("\n", " ")[:240],
                executed_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
            )
        )


def pytest_sessionfinish(session, exitstatus):
    report_path = session.config.getoption("--excel-report")
    if not report_path or not _COLLECTED_RECORDS:
        return
    suite_name = session.config.getoption("--suite-name")
    write_suite_excel_report(report_path, suite_name, _COLLECTED_RECORDS)
