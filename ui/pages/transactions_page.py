from __future__ import annotations

from collections.abc import Sequence

from lib.mobile.base_page import BasePage
from ui.locators.transactions_locators import TransactionsLocators


class TransactionsPage(BasePage):
    locators = TransactionsLocators

    def wait_until_loaded(self) -> None:
        self.wait_until_source_contains_any(
            self.locators.TEXT_TRANSACTIONS,
            self.locators.TEXT_ALL,
            self.locators.TEXT_EXPENSE,
        )

    def should_show_transaction(
        self,
        amount: str,
        category: str | None = None,
        note: str | None = None,
    ) -> None:
        expected_values = [amount]
        if category:
            expected_values.append(category)
        if note:
            expected_values.append(note)
        self.should_show_transaction_values(expected_values)

    def should_show_transaction_values(self, expected_values: Sequence[str]) -> None:
        values = [value for value in expected_values if value]
        if not values:
            raise ValueError("Transaction assertion requires at least one expected value")
        assert self.page_source_contains(*values), (
            f"Expected transaction list to include {values}"
        )
