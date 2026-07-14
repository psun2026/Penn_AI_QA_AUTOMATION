from __future__ import annotations

from collections.abc import Mapping

from lib.utils.data_expectations import expected_value, expected_values
from ui.pages.add_transaction_page import AddTransactionPage
from ui.pages.dashboard_page import DashboardPage
from ui.pages.transactions_page import TransactionsPage


class TransactionFlow:
    """Business logic workflows for Transactions."""

    def __init__(self, driver):
        self.driver = driver
        self.add_page = AddTransactionPage(self.driver)
        self.dashboard_page = DashboardPage(self.driver)
        self.transactions_page = TransactionsPage(self.driver)

    def create_expense(self, amount: str, category: str, note: str) -> None:
        """Complete flow to add an expense transaction."""
        self.add_page.select_expense()
        self.add_page.enter_amount(amount)
        self.add_page.select_category(category)
        self.add_page.enter_note(note)
        self.add_page.save()

    def add_transaction_from_home(self, transaction_data: Mapping[str, str]) -> None:
        """Open the add transaction screen from home and save a valid transaction."""
        self.dashboard_page.open_add_transaction()
        self.add_page.wait_until_loaded()
        self._select_transaction_type(transaction_data)
        self._enter_required_transaction_fields(transaction_data)
        self.add_page.save()

    def submit_invalid_transaction_from_home(self, transaction_data: Mapping[str, str]) -> None:
        """Open the add transaction screen from home and submit invalid data."""
        self.dashboard_page.open_add_transaction()
        self.add_page.wait_until_loaded()
        self._select_transaction_type(transaction_data)
        self._enter_optional_transaction_fields(transaction_data)
        self.add_page.save()

    def should_show_transaction(self, transaction_data: Mapping[str, str]) -> None:
        self.dashboard_page.open_transactions()
        self.transactions_page.wait_until_loaded()
        self.transactions_page.should_show_transaction_values(
            expected_values(
                transaction_data,
                "expected_transaction_values",
                fallback_keys=("amount", "category", "note"),
                required=True,
            )
        )

    def should_reflect_monthly_total(self, transaction_data: Mapping[str, str]) -> None:
        # After saving a transaction the app returns to the home/dashboard on its
        # own, so we only wait for the dashboard to finish loading before
        # asserting the monthly total — no explicit navigation back to home.
        self.dashboard_page.wait_until_loaded()
        self.dashboard_page.should_include_monthly_amount(
            expected_value(
                transaction_data,
                "expected_monthly_total",
                fallback_key="amount",
                required=True,
            )
        )

    def should_show_amount_validation(self, transaction_data: Mapping[str, str]) -> None:
        messages = expected_values(
            transaction_data,
            "expected_validation_messages",
            required=True,
        )
        self.add_page.should_show_amount_validation(*messages)

    def _select_transaction_type(self, transaction_data: Mapping[str, str]) -> None:
        transaction_type = transaction_data.get("transaction_type", "expense").lower()
        if transaction_type == "expense":
            self.add_page.select_expense()
            return
        if transaction_type == "income":
            self.add_page.select_income()
            return
        raise ValueError(f"Unsupported transaction type: {transaction_type!r}")

    def _enter_required_transaction_fields(self, transaction_data: Mapping[str, str]) -> None:
        self.add_page.enter_amount(self._required_value(transaction_data, "amount"))
        self.add_page.select_category(self._required_value(transaction_data, "category"))

        note = transaction_data.get("note")
        if note:
            self.add_page.enter_note(note)

    def _enter_optional_transaction_fields(self, transaction_data: Mapping[str, str]) -> None:
        amount = transaction_data.get("amount")
        if amount:
            self.add_page.enter_amount(amount)

        category = transaction_data.get("category")
        if category:
            self.add_page.select_category(category)

        note = transaction_data.get("note")
        if note:
            self.add_page.enter_note(note)

    def _required_value(self, data: Mapping[str, str], key: str) -> str:
        value = data.get(key)
        if not value:
            raise ValueError(f"Transaction data must include {key!r}")
        return value
