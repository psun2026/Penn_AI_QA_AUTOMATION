from __future__ import annotations

from ui.pages.dashboard_page import DashboardPage
from ui.pages.onboarding_page import OnboardingPage


class AppFlow:
    """Application-level setup and navigation workflows."""

    def __init__(self, driver):
        self.driver = driver
        self.dashboard_page = DashboardPage(self.driver)
        self.onboarding_page = OnboardingPage(self.driver)

    def start_from_clean_state(self) -> None:
        """Launch state expected by tests after Appium reset capabilities."""
        self.onboarding_page.skip_if_present()
        self.dashboard_page.wait_until_loaded()
