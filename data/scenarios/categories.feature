Feature: Categories

  Trackify users can maintain custom categories and use them when recording transactions.

  @p0 @android
  Scenario: Create a custom expense category
    Given the app is launched with clean local data
    And I am on the manage categories screen
    When I create an expense category
    Then the category should appear in the list

  @p0 @android
  Scenario: Use a custom category in a transaction
    Given the app is launched with clean local data
    And a custom expense category exists
    When I add an expense transaction using that category
    Then the transaction should be saved with that category
