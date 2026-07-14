from __future__ import annotations

import csv
import logging
import os
from pathlib import Path

import allure
import pytest

from capabilities import get_appium_server_url, get_capabilities
from lib.mobile.appium_server import ensure_appium_server
from lib.mobile.driver_manager import create_driver
from lib.utils.logging_config import (
    TestLogCapture,
    get_test_log_text,
    setup_framework_logging,
    start_test_log_capture,
    stop_test_log_capture,
)
from lib.utils.screenshots import save_failure_page_source, save_failure_screenshot
from lib.utils.soft_failures import get_soft_failures
from ui.flows.app_flow import AppFlow
from ui.flows.category_flow import CategoryFlow
from ui.flows.transaction_flow import TransactionFlow


LOGGER = logging.getLogger(__name__)
_TEST_LOG_CAPTURES: dict[str, TestLogCapture] = {}


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Configure logging and force allure results under the project root.

    pytest.ini sets ``--alluredir=reports/allure-results`` as a relative path.
    When pytest is launched from a subdirectory (e.g. ``tests/``), that path
    resolves against cwd and scatters allure-results into ``tests/reports/``.
    Rewriting it to an absolute path rooted at ``config.rootdir`` keeps every
    run writing to ``<root>/reports/allure-results`` no matter where pytest is
    started from.
    """
    root_dir = Path(str(config.rootdir))
    log_path = setup_framework_logging(root_dir)
    LOGGER.info("Framework logging initialized: %s", log_path)

    allure_dir = getattr(config.option, "allure_report_dir", None)
    if not allure_dir:
        return
    path = Path(str(allure_dir))
    if path.is_absolute():
        return
    config.option.allure_report_dir = str(Path(str(config.rootdir)) / path)


# ---------------------------------------------------------------------------
# Data loading helpers
# ---------------------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def _load_csv(filename: str) -> list[dict[str, str]]:
    """Load rows from a CSV file in the data/ directory."""
    with open(DATA_DIR / filename, newline="", encoding="utf-8") as f:
        return [
            {key: (value or "").strip() for key, value in row.items()}
            for row in csv.DictReader(f)
        ]


def _rows_with(rows: list[dict[str, str]], **filters: str) -> list[dict[str, str]]:
    return [
        row
        for row in rows
        if all(row.get(key, "") == expected for key, expected in filters.items())
    ]


def _rows_without_value(rows: list[dict[str, str]], key: str) -> list[dict[str, str]]:
    return [row for row in rows if not row.get(key)]


def _rows_with_value(rows: list[dict[str, str]], key: str) -> list[dict[str, str]]:
    return [row for row in rows if row.get(key)]


def _case_id(row: dict[str, str]) -> str:
    return row.get("case_id") or "csv_row"


TRANSACTIONS = _load_csv("transactions.csv")
CATEGORIES = _load_csv("categories.csv")
CATEGORY_TRANSACTIONS = _load_csv("category_transactions.csv")


def _format_soft_failures(failures: tuple[str, ...]) -> str:
    lines = ["Soft assertion failures:"]
    lines.extend(f"{index}. {failure}" for index, failure in enumerate(failures, start=1))
    return "\n".join(lines)


def _should_attach_test_log(report) -> bool:
    mode = os.getenv("TRACKIFY_ATTACH_TEST_LOGS", "failed").strip().lower()
    if mode in {"0", "false", "no", "off", "never"}:
        return False
    if mode == "always":
        return report.when == "call" or report.failed
    return report.failed


def _attach_test_runtime_log(item, report) -> None:
    if not _should_attach_test_log(report):
        return
    if getattr(item, "_trackify_test_log_attached", False):
        return

    capture = _TEST_LOG_CAPTURES.get(item.nodeid)
    text = get_test_log_text(capture).strip()
    if not text:
        return

    try:
        allure.attach(
            text,
            name="test runtime log",
            attachment_type=allure.attachment_type.TEXT,
        )
        item._trackify_test_log_attached = True
    except Exception:
        LOGGER.exception("Failed to attach test runtime log")


# ---------------------------------------------------------------------------
# Test data fixtures  (loaded from data/*.csv)
# ---------------------------------------------------------------------------

@pytest.fixture(params=_rows_without_value(TRANSACTIONS, "expected_validation_messages"), ids=_case_id)
def expense_transaction(request) -> dict[str, str]:
    """Valid expense transaction data from transactions.csv."""
    return request.param


@pytest.fixture(params=_rows_with_value(TRANSACTIONS, "expected_validation_messages"), ids=_case_id)
def invalid_transaction(request) -> dict[str, str]:
    """Invalid transaction data from transactions.csv."""
    return request.param


@pytest.fixture(params=_rows_with(CATEGORIES, category_type="expense"), ids=_case_id)
def expense_category(request) -> dict[str, str]:
    """Expense category data from categories.csv."""
    return request.param


@pytest.fixture(params=_rows_with(CATEGORY_TRANSACTIONS, transaction_type="expense"), ids=_case_id)
def category_transaction(request) -> dict[str, str]:
    """Transaction data that uses a custom category from category_transactions.csv."""
    return request.param


# ---------------------------------------------------------------------------
# Flow and Appium driver fixtures
# ---------------------------------------------------------------------------

def pytest_runtest_setup(item):
    capture = start_test_log_capture(item.nodeid)
    _TEST_LOG_CAPTURES[item.nodeid] = capture
    LOGGER.info("Test started")


def pytest_runtest_logfinish(nodeid, location):
    capture = _TEST_LOG_CAPTURES.pop(nodeid, None)
    if capture is None:
        return
    LOGGER.info("Test finished")
    stop_test_log_capture(capture)


@pytest.hookimpl(hookwrapper=True, trylast=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    if report.when == "call":
        soft_failures = get_soft_failures(item.funcargs.get("driver"))
        if soft_failures:
            failure_text = _format_soft_failures(soft_failures)
            report.sections.append(("soft failures", failure_text))
            try:
                allure.attach(
                    failure_text,
                    name="soft assertion failures",
                    attachment_type=allure.attachment_type.TEXT,
                )
            except Exception:
                pass
            if report.passed:
                report.outcome = "failed"
                report.longrepr = failure_text

    LOGGER.info(
        "Test phase finished: phase=%s outcome=%s duration=%.3fs",
        report.when,
        report.outcome,
        report.duration,
    )
    _attach_test_runtime_log(item, report)

    if report.when not in {"setup", "call"} or not report.failed:
        return

    appium_driver = item.funcargs.get("driver")
    if appium_driver is None:
        return

    screenshot_path = save_failure_screenshot(appium_driver, item.nodeid)
    if screenshot_path and screenshot_path.exists():
        allure.attach.file(
            str(screenshot_path),
            name="failure screenshot",
            attachment_type=allure.attachment_type.PNG,
        )

    page_source_path = save_failure_page_source(appium_driver, item.nodeid)
    if page_source_path and page_source_path.exists():
        allure.attach.file(
            str(page_source_path),
            name="failure page source",
            attachment_type=allure.attachment_type.XML,
        )


@pytest.fixture(scope="session", autouse=True)
def appium_server():
    server = ensure_appium_server(get_appium_server_url())
    yield
    server.stop()


@pytest.fixture
def driver(request):
    appium_driver = create_driver(
        capabilities=get_capabilities(),
        server_url=get_appium_server_url(),
    )
    yield appium_driver

    appium_driver.quit()


@pytest.fixture
def app_flow(driver) -> AppFlow:
    return AppFlow(driver)


@pytest.fixture
def transaction_flow(driver) -> TransactionFlow:
    return TransactionFlow(driver)


@pytest.fixture
def category_flow(driver) -> CategoryFlow:
    return CategoryFlow(driver)
