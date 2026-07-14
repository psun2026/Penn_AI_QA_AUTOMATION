from appium.webdriver.common.appiumby import AppiumBy


class CategoriesLocators:
    """Categories page element identifiers."""

    # Generic text input field for category name entry
    TEXT_INPUT = (AppiumBy.CLASS_NAME, "android.widget.EditText")

    # Button labels for opening the create category form
    LABEL_MANAGE_CATEGORIES = "Manage Categories"
    LABEL_NEW_CATEGORY = "New Category"
    LABEL_ADD_CATEGORY = "Add Category"
    LABEL_CREATE_CATEGORY = "Create Category"
    LABEL_ADD = "Add"
    TEXT_DEFAULT_CATEGORIES = "DEFAULT CATEGORIES"
    HINT_CATEGORY_NAME = "Category Name"

    # Expense / Income type selector labels
    LABEL_EXPENSE = "Expense"
    LABEL_EXPENSES = "Expenses"

    # Save / confirm button labels
    LABEL_SAVE = "Save"
    LABEL_UPDATE = "Update Category"
