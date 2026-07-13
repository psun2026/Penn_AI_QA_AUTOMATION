from __future__ import annotations

import json
from collections.abc import Mapping
from contextlib import contextmanager
from datetime import datetime
from typing import Any, Iterator

import allure


def _now() -> str:
    return datetime.now().strftime("%H:%M:%S")


def attach_csv_data(name: str, data: Mapping[str, str]) -> None:
    case_id = data.get("case_id")
    if case_id:
        allure.dynamic.parameter("case_id", case_id)

    allure.attach(
        json.dumps(dict(data), indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )


def attach_screenshot(name: str, source: Any) -> None:
    """Capture a screenshot and attach it to the allure report.

    The attachment name is suffixed with the capture time (HH:MM:SS) so every
    screenshot in the report carries a visible timestamp.
    """
    driver = getattr(source, "driver", source)
    try:
        png = driver.get_screenshot_as_png()
    except Exception:
        return

    allure.attach(
        png,
        name=f"{name} ({_now()})",
        attachment_type=allure.attachment_type.PNG,
    )


@contextmanager
def step(name: str) -> Iterator[None]:
    """Allure step wrapper that prefixes the step name with a start timestamp.

    Usage::

        from lib.utils.allure_helpers import step
        with step("Given the app is launched"):
            ...

    Renders in the report as ``[12:59:43] Given the app is launched`` while
    preserving allure's default per-step duration display.
    """
    with allure.step(f"[{_now()}] {name}"):
        yield
