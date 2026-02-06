Feature: Flight Search Testing
  As a user
  I want to search for flights
  So that I can find available flights from origin to destination

  Background:
    Given the flight test data is loaded from Excel

  Scenario: Search for flights from New York to London
    Given I have a flight search request with origin "New York" and destination "London"
    When I perform a flight search
    Then the search should be successful
    And the response should contain the destination "London"

  Scenario: Search for flights from Paris to Berlin
    Given I have a flight search request with origin "Paris" and destination "Berlin"
    When I perform a flight search
    Then the search should be successful
    And the response should contain the destination "Berlin"

  Scenario Outline: Search flights using Excel test data
    Given I have a flight search request with origin "<Origin>" and destination "<Destination>"
    When I perform a flight search
    Then the search should be successful
    And the response should contain the destination "<Destination>"

    Examples:
      | Origin    | Destination |
      | New York  | London      |
      | Paris     | Berlin      |

  Scenario: Flight search with missing destination
    Given I have a flight search request with origin "New York" and empty destination
    When I perform a flight search
    Then the API should handle the validation error

  Scenario: API health check
    Given the API client is initialized
    When I check the API health status
    Then the API should be accessible
    And the response status should be 200
