from __future__ import annotations

from collections.abc import Mapping

from lib.utils.data_expectations import expected_values
from ui.pages.categories_page import CategoriesPage
from ui.pages.dashboard_page import DashboardPage


class CategoryFlow:
    """Business logic workflows for Categories."""

    def __init__(self, driver):
        self.driver = driver
        self.categories_page = CategoriesPage(self.driver)
        self.dashboard_page = DashboardPage(self.driver)

    def create_expense_category(self, name: str) -> None:
        """Complete flow to create a new expense category."""
        self.categories_page.open_create_category()
        self.categories_page.select_expense_type()
        self.categories_page.enter_category_name(name)
        self.categories_page.save_category()

    def create_expense_category_from_home(
        self,
        category_data: Mapping[str, str],
        *,
        return_home: bool = False,
    ) -> None:
        """Open category management from home and create an expense category."""
        category_type = category_data.get("category_type", "expense").lower()
        if category_type != "expense":
            raise ValueError(f"Unsupported category type: {category_type!r}")

        self.dashboard_page.open_categories()
        self.create_expense_category(self._category_name(category_data))

        if return_home:
            self.dashboard_page.open_home()

    def should_show_category(self, category_data: Mapping[str, str]) -> None:
        self.categories_page.should_contain_category_values(
            expected_values(
                category_data,
                "expected_category_values",
                fallback_keys=("name", "category"),
                required=True,
            )
        )

    def _category_name(self, category_data: Mapping[str, str]) -> str:
        name = category_data.get("name") or category_data.get("category")
        if not name:
            raise ValueError("Category data must include 'name' or 'category'")
        return name
