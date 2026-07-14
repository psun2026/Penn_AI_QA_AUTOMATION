Feature: Transactions

  Trackify users can record expense and income transactions and see the impact in the app.

  @p0 @android
  Scenario: Add a valid expense transaction
    Given the app is launched with clean local data
    And I am on the add transaction screen
    When I add an expense transaction
    Then the transaction should appear in the list
    And the monthly total should reflect the transaction

  @p0 @android @negative
  Scenario: Prevent saving a transaction without a valid amount
    Given the app is launched with clean local data
    And I am on the add transaction screen
    When I try to save a transaction without an amount
    Then I should see an amount validation message
