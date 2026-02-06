Feature: Flight Search UI Testing with BrowserStack
  As a tester
  I want to test flight search functionality in different browsers
  So that I can verify the application works across browsers and operating systems

  Background:
    Given BrowserStack credentials are configured
    And test data is loaded from Excel file

  Scenario: Search flights in Chrome browser
    Given I have a test case with browser "chrome" and OS "Windows 11"
    And the test data contains origin "New York" and destination "London"
    When I open the search page in Chrome browser
    And I search for flights to "London"
    Then the search results should be displayed
    And a screenshot should be saved

  Scenario: Search flights in Firefox browser
    Given I have a test case with browser "firefox" and OS "Windows 11"
    And the test data contains origin "Paris" and destination "Berlin"
    When I open the search page in Firefox browser
    And I search for flights to "Berlin"
    Then the search results should be displayed
    And a screenshot should be saved

  Scenario Outline: Test flight search across different browsers and routes
    Given I have a test case with browser "<Browser>" and OS "<OS>"
    And the test data contains origin "<Origin>" and destination "<Destination>"
    When I open the search page in <Browser> browser
    And I search for flights to "<Destination>"
    Then the search results should be displayed
    And a screenshot should be saved

    Examples:
      | Browser | OS         | Origin    | Destination |
      | chrome  | Windows 11 | New York  | London      |
      | firefox | Windows 11 | Paris     | Berlin      |
