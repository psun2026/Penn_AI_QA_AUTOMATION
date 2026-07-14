from __future__ import annotations

import allure

from lib.utils.allure_helpers import attach_csv_data, attach_screenshot, step

# ---------------------------------------------------------------------------
# Auto-generated from: data\scenarios\categories.feature
# Run:  python scripts/generate_from_bdd.py  to regenerate skeleton
# ---------------------------------------------------------------------------


@allure.parent_suite("Trackify Mobile")
@allure.suite("Categories")
@allure.feature("Categories")
class TestCategories:
    """Feature: Categories

    Trackify users can maintain custom categories and use them
    when recording transactions.
    """

    @allure.title("Create a custom expense category")
    @allure.story("Maintain custom categories")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_a_custom_expense_category(
        self,
        app_flow,
        category_flow,
        expense_category,
    ):
        """
        Scenario: Create a custom expense category

        Given the app is launched with clean local data
        And I am on the manage categories screen
        When I create an expense category
        Then the category should appear in the list
        """
        attach_csv_data("expense category data", expense_category)

        with step("Given the app is launched with clean local data"):
            app_flow.start_from_clean_state()
            attach_screenshot("home after clean launch", app_flow)

        with step("When I create an expense category"):
            category_flow.create_expense_category_from_home(expense_category)
            attach_screenshot("after creating expense category", category_flow)

        with step("Then the category should appear in the list"):
            category_flow.should_show_category(expense_category)
            attach_screenshot("category list shows custom category", category_flow)

    @allure.title("Use a custom category in a transaction")
    @allure.story("Use custom categories for transactions")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_use_a_custom_category_in_a_transaction(
        self,
        app_flow,
        category_flow,
        transaction_flow,
        category_transaction,
    ):
        """
        Scenario: Use a custom category in a transaction

        Given the app is launched with clean local data
        And a custom expense category exists
        When I add an expense transaction using that category
        Then the transaction should be saved with that category
        """
        attach_csv_data("category transaction data", category_transaction)

        with step("Given the app is launched with clean local data"):
            app_flow.start_from_clean_state()
            attach_screenshot("home after clean launch", app_flow)

        with step("And a custom expense category exists"):
            category_flow.create_expense_category_from_home(
                category_transaction,
                return_home=True,
            )
            attach_screenshot("home after creating custom category", category_flow)

        with step("When I add an expense transaction using that category"):
            transaction_flow.add_transaction_from_home(category_transaction)
            attach_screenshot("after saving transaction with custom category", transaction_flow)

        with step("Then the transaction should be saved with that category"):
            transaction_flow.should_show_transaction(category_transaction)
            attach_screenshot("transaction list shows custom category", transaction_flow)
