from appium.webdriver.common.appiumby import AppiumBy


class DashboardLocators:
    """Dashboard (Home) page element identifiers."""

    # Page load verification strings
    TEXT_RECENT_TRANSACTIONS = "Recent Transactions"
    TEXT_NO_TRANSACTIONS = "No transactions yet"
    TEXT_THIS_MONTH = "This Month"

    # Navigation labels
    LABEL_HOME = "Home"
    LABEL_TRANSACTIONS = "Transactions"
    LABEL_SEE_ALL = "See All"
    LABEL_CATEGORIES = "Categories"
    LABEL_SETTINGS = "Settings"

    # Add transaction entry point (FAB button label on dashboard)
    LABEL_ADD_EXPENSE = "Expense"
