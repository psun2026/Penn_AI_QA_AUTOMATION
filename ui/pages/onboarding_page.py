from __future__ import annotations

from lib.mobile.base_page import BasePage
from ui.locators.onboarding_locators import OnboardingLocators


class OnboardingPage(BasePage):
    locators = OnboardingLocators

    def skip_if_present(self) -> None:
        """Dismiss up to 4 onboarding screens if they appear."""
        for _ in range(4):
            tapped = False
            for label in self.locators.POSSIBLE_DISMISS_LABELS:
                if self._tap_label_if_visible(label):
                    tapped = True
                    break
            if not tapped:
                return

    def _tap_label_if_visible(self, label: str) -> bool:
        if self.is_accessibility_visible(label, timeout=1):
            self.tap_accessibility(label, timeout=1)
            return True
        if self.is_text_visible(label, timeout=1):
            self.tap_text(label, timeout=1)
            return True
        return False
