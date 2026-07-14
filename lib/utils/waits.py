from __future__ import annotations

import os

from selenium.webdriver.support.ui import WebDriverWait


def default_timeout() -> int:
    raw = os.getenv("DEFAULT_WAIT_SECONDS", "10")
    try:
        return int(raw)
    except ValueError:
        return 10


def wait_until(driver, condition, timeout: int | None = None):
    return WebDriverWait(driver, timeout or default_timeout()).until(condition)

