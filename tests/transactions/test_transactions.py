from __future__ import annotations

import allure

from lib.utils.allure_helpers import attach_csv_data, attach_screenshot, step

# ---------------------------------------------------------------------------
# Auto-generated from: data\scenarios\transactions.feature
# Run:  python scripts/generate_from_bdd.py  to regenerate skeleton
# ---------------------------------------------------------------------------


@allure.parent_suite("Trackify Mobile")
@allure.suite("Transactions")
@allure.feature("Transactions")
class TestTransactions:
    """Feature: Transactions

    Trackify users can record expense and income transactions
    and see the impact in the app.
    """

    @allure.title("Add a valid expense transaction")
    @allure.story("Record expense transaction")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_a_valid_expense_transaction(
        self,
        app_flow,
        transaction_flow,
        expense_transaction,
    ):
        """
        Scenario: Add a valid expense transaction

        Given the app is launched with clean local data
        And I am on the add transaction screen
        When I add an expense transaction
        And the monthly total should reflect the transaction
        Then the transaction should appear in the list
        """
        attach_csv_data("expense transaction data", expense_transaction)

        with step("Given the app is launched with clean local data"):
            app_flow.start_from_clean_state()
            attach_screenshot("home after clean launch", app_flow)

        with step("When I add an expense transaction"):
            transaction_flow.add_transaction_from_home(expense_transaction)
            attach_screenshot("after saving expense transaction", transaction_flow)

        with step("And the monthly total should reflect the transaction"):
            transaction_flow.should_reflect_monthly_total(expense_transaction)
            attach_screenshot("home monthly total reflects expense", transaction_flow)

        with step("Then the transaction should appear in the list"):
            transaction_flow.should_show_transaction(expense_transaction)
            attach_screenshot("transaction list shows saved expense", transaction_flow)

    @allure.title("Prevent saving a transaction without a valid amount")
    @allure.story("Validate transaction amount")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_prevent_saving_a_transaction_without_a_valid_amount(
        self,
        app_flow,
        transaction_flow,
        invalid_transaction,
    ):
        """
        Scenario: Prevent saving a transaction without a valid amount

        Given the app is launched with clean local data
        And I am on the add transaction screen
        When I try to save a transaction without an amount
        Then I should see an amount validation message
        """
        attach_csv_data("invalid transaction data", invalid_transaction)

        with step("Given the app is launched with clean local data"):
            app_flow.start_from_clean_state()
            attach_screenshot("home after clean launch", app_flow)

        with step("When I try to save a transaction without an amount"):
            transaction_flow.submit_invalid_transaction_from_home(invalid_transaction)
            attach_screenshot("after submitting transaction without amount", transaction_flow)

        with step("Then I should see an amount validation message"):
            transaction_flow.should_show_amount_validation(invalid_transaction)
            attach_screenshot("amount validation message", transaction_flow)
