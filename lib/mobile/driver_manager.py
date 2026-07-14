from __future__ import annotations

import logging
from typing import Any

from appium import webdriver
from appium.options.common import AppiumOptions


DEFAULT_APPIUM_SERVER_URL = "http://127.0.0.1:4723"
logger = logging.getLogger(__name__)


def create_driver(
    capabilities: dict[str, Any],
    server_url: str = DEFAULT_APPIUM_SERVER_URL,
) -> webdriver.Remote:
    options = AppiumOptions()
    options.load_capabilities(capabilities)
    logger.info(
        "Creating Appium driver: server_url=%s platform=%r device=%r",
        server_url,
        capabilities.get("platformName"),
        capabilities.get("appium:deviceName") or capabilities.get("deviceName"),
    )
    try:
        driver = webdriver.Remote(command_executor=server_url, options=options)
    except Exception:
        logger.exception("Failed to create Appium driver")
        raise
    logger.info("Appium driver created")
    return driver
