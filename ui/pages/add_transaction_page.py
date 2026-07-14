from __future__ import annotations

import logging
import re
import time

import allure
from selenium.common.exceptions import TimeoutException, WebDriverException

from lib.mobile.base_page import BasePage
from lib.utils.soft_failures import record_soft_failure
from ui.locators.add_transaction_locators import AddTransactionLocators


logger = logging.getLogger(__name__)


# Accessibility/text labels that appear on the Add Transaction screen but are
# NOT category chips. Used to filter them out when collecting the visible
# categories from the page source.
_NON_CATEGORY_LABELS = {
    "Add Transaction", "Expense", "Income", "Transfer", "Category",
    "Manage", "Save Transaction", "Save", "Back", "Navigate up",
    "Home", "Transactions", "Categories", "Settings", "See All",
    "Note", "Tags", "Amount",
}

_DATE_RE = re.compile(r"\d{1,2}/\d{1,2}/\d{4}")
_AMOUNT_RE = re.compile(r"^[\d.,]+$")


def _is_candidate_category(label: str) -> bool:
    s = label.strip()
    if not s or len(s) < 2:
        return False
    if s in _NON_CATEGORY_LABELS:
        return False
    if _DATE_RE.search(s):
        return False
    if _AMOUNT_RE.match(s):
        return False
    return True


class AddTransactionPage(BasePage):
    locators = AddTransactionLocators

    # Vertical position (screen-height ratio) of the category chip row on
    # the Add Transaction screen. Tunable if the layout shifts.
    CATEGORY_ROW_Y_RATIO = 0.38

    # Dashboard text markers — used to detect that the app has already
    # navigated away from Add Transaction (save already happened).
    _DASHBOARD_MARKERS = ("Recent Transactions", "No transactions yet", "This Month")

    def wait_until_loaded(self) -> None:
        self.wait_for_visible(self.accessibility_locator(self.locators.LABEL_PAGE_LOADED))

    def select_expense(self) -> None:
        self.tap_accessibility(self.locators.LABEL_EXPENSE)

    def select_income(self) -> None:
        self.tap_accessibility(self.locators.LABEL_INCOME)

    def enter_amount(self, amount: str) -> None:
        self._fill_edit_text_by_index(index=0, value=amount)

    def select_category(self, category: str) -> None:
        """Tap the named category chip in the horizontally-scrolling category row.

        The category list is a horizontal carousel and the target chip is
        often offscreen. Some chips also have their label truncated by the
        UI (e.g. ``"Automation Food"`` may render as ``"Automation"``). If
        only a truncated/fuzzy chip is available, the flow continues by
        tapping it but records a soft failure so the test fails after all steps
        have completed.

        Strategy:
        1. Try a direct exact tap.
        2. Swipe the carousel to scan it: swipe LEFT first (finger R→L, the
           content shifts left and reveals the right-side chips where custom
           categories such as ``Automation Food`` live), then RIGHT to scan
           back to the left side. After each swipe capture a screenshot,
            collect every visible category chip, log it (framework log + allure), and
            retry the tap — first exact, then a fuzzy/prefix match that keeps
            the flow moving while marking the test for failure.
        3. Raise with the full list of categories seen, for diagnosis.
        """
        if self._try_tap_category(category):
            return

        all_seen: list[str] = []
        # Swipe left first (reveals right-side chips), then right (scan back).
        for i, direction in enumerate(("left", "left", "left", "right", "right")):
            self.swipe_horizontal(direction, y_ratio=self.CATEGORY_ROW_Y_RATIO)
            label = f"swipe {i + 1} ({direction})"

            self._attach_screenshot(f"category row after {label}")

            cats = self._collect_visible_categories()
            all_seen.extend(cats)
            self._log_categories(label, cats)

            if self._try_tap_category(category):
                return

            match = self._find_category_match(category, cats)
            if match and match != category:
                logger.warning("Fuzzy category match: expected=%r selected=%r", category, match)
                if self._try_tap_category(match):
                    self._record_fuzzy_category_failure(category, match)
                    return

        unique = sorted(set(all_seen))
        raise TimeoutException(
            f"Category {category!r} not found in the category carousel after "
            f"scrolling left and right. All categories seen: {unique}"
        )

    # ------------------------------------------------------------------
    # Category helpers
    # ------------------------------------------------------------------

    def _try_tap_category(self, category: str) -> bool:
        try:
            self.tap_accessibility(category, timeout=2)
        except TimeoutException:
            return False
        return True

    def _collect_visible_categories(self) -> list[str]:
        """Collect candidate category chip labels from the current page source."""
        source = self.driver.page_source
        labels = set(re.findall(r'content-desc="([^"]+)"', source))
        labels |= set(re.findall(r'text="([^"]+)"', source))
        return sorted(l for l in labels if _is_candidate_category(l))

    @staticmethod
    def _find_category_match(target: str, candidates: list[str]) -> str | None:
        """Find a chip matching ``target``, tolerating truncation.

        Order: exact → prefix (chip is a prefix of target, e.g. chip
        ``"Automation"`` for target ``"Automation Food"``) → substring.
        """
        target_low = target.lower()
        for c in candidates:
            if c.lower() == target_low:
                return c
        for c in candidates:
            cl = c.lower()
            if len(cl) >= 3 and (target_low.startswith(cl) or cl.startswith(target_low)):
                return c
        for c in candidates:
            cl = c.lower()
            if len(cl) >= 3 and (target_low in cl or cl in target_low):
                return c
        return None

    def _record_fuzzy_category_failure(self, expected: str, selected: str) -> None:
        message = (
            f"Expected category chip {expected!r}, but selected fuzzy match "
            f"{selected!r} so the transaction flow could continue."
        )
        logger.warning("Soft failure: %s", message)
        record_soft_failure(self.driver, message)
        try:
            allure.attach(
                message,
                name="soft failure: fuzzy category match",
                attachment_type=allure.attachment_type.TEXT,
            )
        except Exception:
            pass

    def _attach_screenshot(self, name: str) -> None:
        try:
            png = self.driver.get_screenshot_as_png()
            allure.attach(png, name=name, attachment_type=allure.attachment_type.PNG)
        except Exception:
            pass

    @staticmethod
    def _log_categories(label: str, cats: list[str]) -> None:
        body = "\n".join(cats) if cats else "(none)"
        logger.info("Visible categories after %s: %s", label, cats)
        try:
            allure.attach(
                body,
                name=f"categories after {label}",
                attachment_type=allure.attachment_type.TEXT,
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Remaining Add Transaction page actions
    # ------------------------------------------------------------------

    def enter_note(self, note: str) -> None:
        self._fill_edit_text_by_index(index=1, value=note)

    def save(self) -> None:
        """Save the transaction with a robust multi-strategy approach.

        Handles three real-world failure modes observed in Flutter + soft
        keyboard scenarios:

        1. **Already navigated away** — a previous action (e.g. selecting a
           category chip) may have triggered an auto-save or navigation, so
           the Add Transaction screen is gone.  We detect this by checking
           for Dashboard markers and return early.

        2. **Keyboard covering the save button** — the soft keyboard from
           the amount/note input fields can cover the bottom-area save
           button so it is neither tappable nor in the visible viewport.
           We dismiss the keyboard (``driver.hide_keyboard`` → Back key
           fallback with an app-exit guard) and optionally swipe up before
           retrying.

        3. **Save button below the fold** — on smaller screens the Flutter
           layout may render the button below the visible area even without
           a keyboard.  A ``swipe_up`` reveals it.
        """
        # 1. Early exit: already navigated to Dashboard (save already happened)
        if self._is_on_dashboard():
            logger.info("Already on Dashboard — save appears to have already happened")
            return

        # 2. Ensure the save button is reachable (dismiss keyboard / scroll)
        self._ensure_save_button_reachable()

        # Re-check dashboard after keyboard dismissal — the dismiss action
        # may have triggered a save/navigation.
        if self._is_on_dashboard():
            logger.info("On Dashboard after keyboard dismissal — save succeeded")
            return

        # 3. Tap the save button (multiple strategies with dashboard re-checks)
        self._tap_save_button()

    def save_without_amount(self) -> None:
        self.save()

    def should_show_amount_validation(self, *expected_messages: str) -> None:
        if not expected_messages:
            raise ValueError("Amount validation assertion requires CSV expected messages")
        messages = expected_messages
        source = self.driver.page_source or ""
        expected = ", ".join(repr(message) for message in messages)
        snippet = source[:300]
        assert any(message in source for message in messages), (
            "Amount validation error message was not displayed. "
            f"Expected one of: {expected}. "
            f"Current page source (first 300 chars): {snippet!r}"
        )

    # ------------------------------------------------------------------
    # Private helpers — save flow
    # ------------------------------------------------------------------

    def _is_on_dashboard(self) -> bool:
        """Return True if the app has navigated to the Dashboard screen."""
        return self.page_source_contains_any(*self._DASHBOARD_MARKERS)

    def _is_save_visible(self) -> bool:
        """Return True if any save button label is actually visible on screen.

        Uses ``is_accessibility_visible`` / ``is_text_visible`` (which rely on
        WebDriverWait + visibility check) rather than ``page_source_contains``,
        because a button can exist in the XML hierarchy but be covered by the
        keyboard and therefore not tappable.
        """
        for label in self.locators.SAVE_LABELS:
            if self.is_accessibility_visible(label, timeout=1):
                return True
        for label in self.locators.SAVE_LABELS:
            if self.is_text_visible(label, timeout=1):
                return True
        return False

    def _ensure_save_button_reachable(self) -> None:
        """Dismiss the keyboard / scroll so the save button becomes tappable.

        Steps:
        1. If the save button is already visible, return immediately.
        2. Dismiss the keyboard (``driver.hide_keyboard`` first, then Android
           Back key as a reliable Flutter fallback, with an app-exit guard).
        3. Re-check — if the button is now visible, return.
        4. Swipe up to reveal a button that may be below the fold.
        5. Final visibility check; if still not visible, log a warning but do
           not raise — ``_tap_save_button`` will handle the error.
        """
        if self._is_save_visible():
            return

        self._dismiss_keyboard_safely()
        time.sleep(0.3)

        if self._is_save_visible():
            return

        # Keyboard dismissal may have triggered navigation
        if self._is_on_dashboard():
            return

        # Button might be below the fold — swipe up to reveal it
        logger.info("Save button not visible after keyboard dismissal — trying swipe up")
        self.swipe_up()
        time.sleep(0.3)

        if self._is_save_visible():
            return

        if self._is_on_dashboard():
            return

        logger.warning(
            "Save button is not visible after keyboard dismissal and swipe. "
            "Will still attempt tap in _tap_save_button."
        )

    def _dismiss_keyboard_safely(self) -> None:
        """Dismiss the soft keyboard without accidentally leaving the page.

        Strategy:
        1. Check if a keyboard is actually present (``is_keyboard_shown``).
           If not, skip entirely — Back key without a keyboard would navigate
           away from the page.
        2. ``driver.hide_keyboard()`` — Appium's built-in IME hide.
        3. If the keyboard is still shown, press Android Back key
           (``press_keycode(4)``) — reliable for Flutter, but guarded with
           ``current_package`` so we detect if it exited the app.
        """
        # Check if a keyboard is actually present
        keyboard_shown = self._is_keyboard_shown()
        if not keyboard_shown:
            logger.debug("No keyboard detected — skipping keyboard dismissal")
            return

        # Method 1: Appium built-in
        try:
            self.driver.hide_keyboard()
            logger.debug("Keyboard hidden via driver.hide_keyboard")
            time.sleep(0.25)
        except (WebDriverException, Exception) as exc:
            logger.debug("driver.hide_keyboard failed: %s", exc)

        # Confirm the keyboard was actually dismissed
        if not self._is_keyboard_shown():
            logger.debug("Keyboard confirmed dismissed after hide_keyboard")
            return

        # Method 2: Android Back key — reliable for Flutter, but needs guard
        app_package = self.current_package()
        try:
            self.driver.press_keycode(4)
            logger.debug("Pressed Back key to dismiss keyboard")
            time.sleep(0.3)
        except (WebDriverException, Exception) as exc:
            logger.debug("Back key press failed: %s", exc)
            return

        # Guard: Back key must not have exited the app
        current = self.current_package()
        if app_package and current and current != app_package:
            raise TimeoutException(
                "Dismissing the keyboard with Back key exited the app "
                f"({app_package!r} -> {current!r}). The save button was not "
                "reachable and the keyboard dismissal caused navigation away."
            )

    def _is_keyboard_shown(self) -> bool:
        """Return True if the soft keyboard is currently shown."""
        try:
            return bool(self.driver.is_keyboard_shown())
        except (WebDriverException, Exception):
            return False

    def _tap_save_button(self) -> None:
        """Tap the save button using multiple locator strategies.

        Tries accessibility-id → text, then swipes up and retries.  After
        every failed attempt, checks whether we've already navigated to the
        Dashboard (the tap may have succeeded but navigation was delayed).
        """
        labels = self.locators.SAVE_LABELS

        # Strategy 1: accessibility-id
        if self._try_tap_labels(self.tap_first_visible_accessibility, labels):
            return
        if self._check_navigated_after_save_attempt():
            return

        # Strategy 2: text
        if self._try_tap_labels(self.tap_first_visible_text, labels):
            return
        if self._check_navigated_after_save_attempt():
            return

        # Strategy 3: swipe up to reveal, then retry both strategies
        logger.info("Save button not tappable — swiping up to reveal it")
        self.swipe_up()
        time.sleep(0.3)

        if self._try_tap_labels(self.tap_first_visible_accessibility, labels):
            return
        if self._check_navigated_after_save_attempt():
            return

        if self._try_tap_labels(self.tap_first_visible_text, labels):
            return
        if self._check_navigated_after_save_attempt():
            return

        # All strategies exhausted — raise with diagnostic info
        snippet = (self.driver.page_source or "")[:300]
        on_dashboard = self._is_on_dashboard()
        raise TimeoutException(
            f"Could not tap save button. Labels tried: {labels}. "
            f"On dashboard: {on_dashboard}. "
            f"Page source (first 300 chars): {snippet!r}"
        )

    def _try_tap_labels(self, tap_fn, labels: tuple[str, ...]) -> bool:
        """Attempt to tap using *tap_fn* with the given labels. Return True on success."""
        try:
            tap_fn(*labels, timeout=2)
            logger.info("Save button tapped successfully")
            return True
        except (TimeoutException, Exception):
            return False

    def _check_navigated_after_save_attempt(self) -> bool:
        """Check if a failed tap attempt actually triggered navigation.

        Sometimes the tap lands on the element but the element disappears
        before Appium confirms the click, raising a stale-element error.
        If the app has navigated to the Dashboard, the save succeeded.
        """
        time.sleep(0.3)
        if self._is_on_dashboard():
            logger.info("On Dashboard after save attempt — save succeeded")
            return True
        return False

    def _fill_edit_text_by_index(self, index: int, value: str) -> None:
        """Locate the nth EditText on screen and type the given value."""
        inputs = self.driver.find_elements(*self.locators.EDIT_TEXT)
        if len(inputs) <= index:
            raise AssertionError(
                f"Could not find EditText at index {index}. "
                "Confirm locator with Appium Inspector."
            )

        element = inputs[index]
        element.click()
        element.clear()
        element.send_keys(value)

        current_value = element.get_attribute("text") or ""
        if current_value != value and hasattr(element, "set_value"):
            element.set_value(value)
            current_value = element.get_attribute("text") or ""

        assert current_value == value, (
            f"Expected EditText[{index}] to contain {value!r}, got {current_value!r}"
        )
