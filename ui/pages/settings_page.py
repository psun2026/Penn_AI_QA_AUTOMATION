from __future__ import annotations

from lib.mobile.base_page import BasePage
from ui.locators.settings_locators import SettingsLocators


class SettingsPage(BasePage):
    locators = SettingsLocators
    def open_backup_restore(self) -> None:
        self.tap_first_visible_text("Backup & Restore", "Backup")

    def should_show_backup_controls(self) -> None:
        assert self.page_source_contains_any("Backup", "Restore", "CSV"), (
            "Expected backup or export controls to be visible"
        )
