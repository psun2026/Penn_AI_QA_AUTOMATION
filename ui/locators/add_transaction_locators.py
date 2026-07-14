from appium.webdriver.common.appiumby import AppiumBy


class AddTransactionLocators:
    """Add Transaction page element identifiers."""

    # Generic EditText locator — used to find all input fields by index
    EDIT_TEXT = (AppiumBy.CLASS_NAME, "android.widget.EditText")

    # Accessibility labels used to identify interactive elements
    LABEL_PAGE_LOADED = "Add Transaction"   # Confirms the page has fully opened
    LABEL_EXPENSE = "Expense"               # Expense type selector tab
    LABEL_INCOME = "Income"                 # Income type selector tab
    LABEL_SAVE = "Save Transaction"         # Save / submit button
    SAVE_LABELS = ("Save Transaction", "Save")
