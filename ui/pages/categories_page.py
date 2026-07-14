from __future__ import annotations

from collections.abc import Sequence

from lib.mobile.base_page import BasePage
from ui.locators.categories_locators import CategoriesLocators


class CategoriesPage(BasePage):
    locators = CategoriesLocators

    def wait_until_loaded(self) -> None:
        self.wait_until_source_contains_any(
            self.locators.LABEL_MANAGE_CATEGORIES,
            self.locators.LABEL_ADD_CATEGORY,
            self.locators.TEXT_DEFAULT_CATEGORIES,
        )

    def open_create_category(self) -> None:
        self.tap_first_visible_label(
            self.locators.LABEL_ADD_CATEGORY,
            self.locators.LABEL_CREATE_CATEGORY,
            self.locators.LABEL_ADD,
        )
        self.wait_until_source_contains_any(
            self.locators.LABEL_NEW_CATEGORY,
            self.locators.HINT_CATEGORY_NAME,
            self.locators.LABEL_CREATE_CATEGORY,
        )

    def select_expense_type(self) -> None:
        self.tap_first_visible_label(
            self.locators.LABEL_EXPENSE,
            self.locators.LABEL_EXPENSES,
        )

    def enter_category_name(self, name: str) -> None:
        self.type_text(self.locators.TEXT_INPUT, name)

    def save_category(self) -> None:
        self.tap_keyboard_done_button()
        if not self.page_source_contains(self.locators.LABEL_CREATE_CATEGORY):
            self.tap_keyboard_dismiss_button()
        self.tap_first_visible_label(
            self.locators.LABEL_CREATE_CATEGORY,
            self.locators.LABEL_SAVE,
            self.locators.LABEL_UPDATE,
        )
        self.wait_until_loaded()

    def should_contain_category(self, name: str) -> None:
        self.should_contain_category_values((name,))

    def should_contain_category_values(self, expected_values: Sequence[str]) -> None:
        values = [value for value in expected_values if value]
        if not values:
            raise ValueError("Category assertion requires at least one expected value")

        if self.page_source_contains(*values):
            return

        for _ in range(3):
            self.swipe_up()
            if self.page_source_contains(*values):
                return

        raise AssertionError(f"Expected category list to include {values}")
