from __future__ import annotations

import logging
import re
import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from lib.utils.waits import default_timeout


logger = logging.getLogger(__name__)


class BasePage:
    def __init__(self, driver):
        self.driver = driver

    def wait_for_visible(self, locator: tuple[str, str], timeout: int | None = None):
        effective_timeout = timeout or default_timeout()
        logger.debug("Waiting for visible element: locator=%s timeout=%s", locator, effective_timeout)
        return WebDriverWait(self.driver, effective_timeout).until(
            ec.visibility_of_element_located(locator)
        )

    def wait_for_clickable(self, locator: tuple[str, str], timeout: int | None = None):
        effective_timeout = timeout or default_timeout()
        logger.debug("Waiting for clickable element: locator=%s timeout=%s", locator, effective_timeout)
        return WebDriverWait(self.driver, effective_timeout).until(
            ec.element_to_be_clickable(locator)
        )

    def tap(self, locator: tuple[str, str], timeout: int | None = None) -> None:
        logger.debug("Tapping element: locator=%s timeout=%s", locator, timeout)
        self.wait_for_clickable(locator, timeout).click()

    def accessibility_locator(self, label: str) -> tuple[str, str]:
        return (AppiumBy.ACCESSIBILITY_ID, label)

    def tap_accessibility(self, label: str, timeout: int | None = None) -> None:
        logger.debug("Tapping accessibility label: label=%r timeout=%s", label, timeout)
        self.tap(self.accessibility_locator(label), timeout)

    def tap_screen_ratio(self, x_ratio: float, y_ratio: float) -> None:
        size = self.driver.get_window_size()
        logger.debug("Tapping screen ratio: x_ratio=%.2f y_ratio=%.2f size=%s", x_ratio, y_ratio, size)
        self.driver.execute_script(
            "mobile: clickGesture",
            {
                "x": int(size["width"] * x_ratio),
                "y": int(size["height"] * y_ratio),
            },
        )

    def is_accessibility_visible(self, label: str, timeout: int = 2) -> bool:
        try:
            self.wait_for_visible(self.accessibility_locator(label), timeout=timeout)
        except TimeoutException:
            return False
        return True

    def type_text(self, locator: tuple[str, str], value: str, clear: bool = True) -> None:
        logger.debug("Typing text: locator=%s length=%d clear=%s", locator, len(value), clear)
        element = self.wait_for_visible(locator)
        element.click()
        if clear:
            element.clear()
        element.send_keys(value)

        current_value = element.get_attribute("text") or ""
        if current_value != value and hasattr(element, "set_value"):
            element.set_value(value)
            current_value = element.get_attribute("text") or ""

        assert current_value == value, (
            f"Expected input to contain {value!r}, got {current_value!r}"
        )

    def text_locator(self, text: str, exact: bool = True) -> tuple[str, str]:
        escaped = text.replace('"', '\\"')
        if exact:
            expression = f'new UiSelector().text("{escaped}")'
        else:
            expression = f'new UiSelector().textContains("{escaped}")'
        return (AppiumBy.ANDROID_UIAUTOMATOR, expression)

    def tap_text(self, text: str, exact: bool = True, timeout: int | None = None) -> None:
        logger.debug("Tapping text: text=%r exact=%s timeout=%s", text, exact, timeout)
        self.tap(self.text_locator(text, exact), timeout)

    def tap_first_visible_text(self, *labels: str, timeout: int | None = None) -> str:
        last_error: Exception | None = None
        for label in labels:
            try:
                self.tap_text(label, timeout=timeout)
                logger.debug("Tapped first visible text: label=%r", label)
                return label
            except Exception as exc:
                last_error = exc
        raise TimeoutException(f"None of these labels were tappable: {labels}") from last_error

    def tap_first_visible_accessibility(self, *labels: str, timeout: int | None = None) -> str:
        last_error: Exception | None = None
        for label in labels:
            try:
                self.tap_accessibility(label, timeout=timeout)
                logger.debug("Tapped first visible accessibility label: label=%r", label)
                return label
            except Exception as exc:
                last_error = exc
        raise TimeoutException(f"None of these accessibility labels were tappable: {labels}") from last_error

    def tap_first_visible_label(self, *labels: str, timeout: int | None = None) -> str:
        last_error: Exception | None = None
        for label in labels:
            try:
                self.tap_accessibility(label, timeout=timeout)
                logger.debug("Tapped first visible label by accessibility: label=%r", label)
                return label
            except Exception as exc:
                last_error = exc

            try:
                self.tap_text(label, timeout=timeout)
                logger.debug("Tapped first visible label by text: label=%r", label)
                return label
            except Exception as exc:
                last_error = exc

        raise TimeoutException(f"None of these labels were tappable: {labels}") from last_error

    def hide_keyboard_if_present(self, use_back_key: bool = False) -> None:
        try:
            self.driver.hide_keyboard()
            logger.debug("Keyboard hidden through driver.hide_keyboard")
            time.sleep(0.25)
        except WebDriverException as exc:
            logger.debug("driver.hide_keyboard was not available: %s", exc)
            pass

        self.tap_keyboard_dismiss_button()

        if not use_back_key:
            return

        try:
            self.driver.press_keycode(4)
            logger.debug("Dismissed keyboard with Android back key")
            time.sleep(0.25)
        except WebDriverException as exc:
            logger.debug("Android back key did not dismiss keyboard: %s", exc)
            return

    def tap_keyboard_dismiss_button(self) -> None:
        try:
            time.sleep(0.5)
            self.tap_screen_ratio(0.14, 0.97)
            logger.debug("Tapped keyboard dismiss button area")
            time.sleep(0.25)
        except WebDriverException as exc:
            logger.debug("Keyboard dismiss tap failed: %s", exc)
            pass

    def tap_keyboard_done_button(self) -> None:
        try:
            time.sleep(0.5)
            self.tap_screen_ratio(0.93, 0.91)
            logger.debug("Tapped keyboard done button area")
            time.sleep(0.25)
        except WebDriverException as exc:
            logger.debug("Keyboard done tap failed: %s", exc)
            pass

    def swipe_up(self) -> None:
        size = self.driver.get_window_size()
        x = int(size["width"] * 0.5)
        logger.debug("Swiping up: size=%s", size)
        self.driver.execute_script(
            "mobile: dragGesture",
            {
                "startX": x,
                "startY": int(size["height"] * 0.76),
                "endX": x,
                "endY": int(size["height"] * 0.34),
            },
        )

    def swipe_horizontal(
        self,
        direction: str,
        y_ratio: float = 0.5,
        height_ratio: float = 0.15,
        percent: float = 0.8,
        speed: int = 2000,
        edge_inset_ratio: float = 0.1,
    ) -> None:
        """Swipe horizontally within a band at the given vertical position.

        Uses the uiautomator2 ``mobile: swipeGesture`` API (direction + percent
        + a bounding rect), which is the parameter shape required by current
        appium-uiautomator2-driver versions.

        direction (finger travel):
            ``"left"``  — finger right → left (reveals right-side content).
            ``"right"`` — finger left → right (reveals left-side content).
        y_ratio: vertical center of the swipe band (screen-height ratio).
        height_ratio: height of the swipe band (screen-height ratio).
        percent: swipe distance as a fraction of the band width.
        edge_inset_ratio: inset the bounding rect on each horizontal side
            (as a fraction of screen width) so the swipe doesn't start from
            the screen's left/right edges. **Required on devices with Android
            gesture navigation**, where edge swipes are intercepted as system
            gestures (left-edge → right = BACK, right-edge → left = RECENTS)
            and would back the user out of the app instead of scrolling the
            carousel.
        """
        if direction not in ("left", "right"):
            raise ValueError(f"Invalid swipe direction: {direction!r}")
        size = self.driver.get_window_size()
        band_height = int(size["height"] * height_ratio)
        top = int(size["height"] * y_ratio) - band_height // 2
        left = int(size["width"] * edge_inset_ratio)
        width = int(size["width"] * (1 - 2 * edge_inset_ratio))
        logger.debug(
            "Swiping horizontally: direction=%s y_ratio=%.2f height_ratio=%.2f "
            "percent=%.2f speed=%s rect=(%s,%s,%s,%s)",
            direction,
            y_ratio,
            height_ratio,
            percent,
            speed,
            left,
            top,
            width,
            band_height,
        )
        self.driver.execute_script(
            "mobile: swipeGesture",
            {
                "left": left,
                "top": top,
                "width": width,
                "height": band_height,
                "direction": direction,
                "percent": percent,
                "speed": speed,
            },
        )

    def is_text_visible(self, text: str, exact: bool = True, timeout: int = 2) -> bool:
        try:
            self.wait_for_visible(self.text_locator(text, exact), timeout=timeout)
        except TimeoutException:
            return False
        return True

    def page_source_contains(self, *values: str) -> bool:
        source = self.driver.page_source
        result = all(value in source for value in values)
        logger.debug("Page source contains all values=%s result=%s", values, result)
        return result

    def page_source_contains_any(self, *values: str) -> bool:
        source = self.driver.page_source
        result = any(value in source for value in values)
        logger.debug("Page source contains any values=%s result=%s", values, result)
        return result

    def wait_until_source_contains_any(self, *values: str, timeout: int | None = None) -> None:
        effective_timeout = timeout or default_timeout()
        logger.debug(
            "Waiting until page source contains any value: values=%s timeout=%s",
            values,
            effective_timeout,
        )
        wait = WebDriverWait(self.driver, effective_timeout)
        try:
            wait.until(
                lambda driver: any(value in driver.page_source for value in values)
            )
        except TimeoutException as exc:
            snippet = (self.driver.page_source or "")[:200]
            logger.warning("Timed out waiting for page source values=%s snippet=%r", values, snippet)
            raise TimeoutException(
                f"Timed out waiting for page source to contain any of {list(values)}. "
                f"Current page source (first 200 chars): {snippet!r}"
            ) from exc

    def current_package(self) -> str:
        """Return the package name of the app currently in the foreground.

        Returns an empty string if the driver does not expose it. Useful for
        detecting whether a Back key press accidentally left the app.
        """
        try:
            package = self.driver.current_package or ""
            logger.debug("Current package: %s", package)
            return package
        except WebDriverException as exc:
            logger.debug("Could not read current package: %s", exc)
            return ""

    def amount_pattern(self, amount: str) -> re.Pattern[str]:
        escaped = re.escape(amount)
        return re.compile(rf"(\$|USD|SGD|HKD|MYR|CNY|¥)?\s*{escaped}")
