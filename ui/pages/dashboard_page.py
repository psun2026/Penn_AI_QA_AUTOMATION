from __future__ import annotations

from selenium.common.exceptions import TimeoutException

from lib.mobile.base_page import BasePage
from ui.locators.dashboard_locators import DashboardLocators


class DashboardPage(BasePage):
    locators = DashboardLocators

    def wait_until_loaded(self) -> None:
        self.wait_until_source_contains_any(
            self.locators.TEXT_RECENT_TRANSACTIONS,
            self.locators.TEXT_NO_TRANSACTIONS,
            self.locators.TEXT_THIS_MONTH,
        )

    def open_add_transaction(self) -> None:
        self.tap_accessibility(self.locators.LABEL_ADD_EXPENSE)

    def open_transactions(self) -> None:
        if self.is_accessibility_visible(self.locators.LABEL_SEE_ALL, timeout=2):
            self.tap_accessibility(self.locators.LABEL_SEE_ALL)
            return
        self.tap_accessibility(self.locators.LABEL_TRANSACTIONS)

    def open_home(self) -> None:
        """Navigate to the Home/Dashboard screen from any context.

        Strategy:
        1. If the Home tab is reachable in the bottom nav, tap it directly.
           Uses both accessibility-id and text matching, because bottom-nav
           tabs are sometimes labelled via ``text`` rather than ``content-desc``
           (a single-strategy accessibility check previously missed the tab and
           fell through to the Back-key branch).
        2. Otherwise press the Android Back key to exit the current sub-page
           (e.g. Manage Categories) until the Dashboard is loaded. A package
           guard stops the loop and raises a clear error if a Back press
           accidentally exits the app — which is what happens when Back is
           pressed on a main tab page (Transactions/Home/Categories/Settings).
        """
        try:
            self.tap_first_visible_label(self.locators.LABEL_HOME, timeout=4)
            self.wait_until_loaded()
            return
        except TimeoutException:
            pass

        # Sub-page without bottom nav (e.g. Manage Categories) — use Back key.
        app_package = self.current_package()
        for _ in range(5):
            # Guard: a previous Back press may have left the app entirely.
            current = self.current_package()
            if app_package and current and current != app_package:
                raise TimeoutException(
                    "open_home: Android Back key exited the app "
                    f"({app_package!r} -> {current!r}). The Home tab was not "
                    "tappable and Back navigation left the app instead of "
                    "returning to the Dashboard."
                )
            if self.page_source_contains_any(
                self.locators.TEXT_RECENT_TRANSACTIONS,
                self.locators.TEXT_NO_TRANSACTIONS,
                self.locators.TEXT_THIS_MONTH,
            ):
                break
            self.driver.back()
        self.wait_until_loaded()


    def open_categories(self) -> None:
        try:
            self.tap_first_visible_label(
                self.locators.LABEL_CATEGORIES,
                "Category",
                timeout=2,
            )
            return
        except Exception:
            pass

        self.open_add_transaction()
        self.wait_until_source_contains_any("Add Transaction", "Manage")
        self.tap_first_visible_label("Manage")
        self.wait_until_source_contains_any(
            "Manage Categories",
            self.locators.LABEL_CATEGORIES,
            "Add Category",
        )

    def open_settings(self) -> None:
        self.tap_first_visible_label(self.locators.LABEL_SETTINGS)

    def should_include_monthly_amount(self, amount: str) -> None:
        assert self.page_source_contains(amount), (
            f"Expected monthly overview to include amount {amount!r}"
        )
