"""
Step definitions for BDD flight search tests.
Uses pytest-bdd to implement Gherkin scenarios.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any, Dict

import pytest
from pytest_bdd import given, when, then, parsers, scenario
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import ElementNotInteractableException, StaleElementReferenceException

from data_reader import load_flight_test_data
from test_api_flights import FlightAPIClient


# Shared context for scenarios
@pytest.fixture(scope="function")
def context():
    """Shared context dictionary for step definitions."""
    return {}


# API Testing Steps
@given("the flight test data is loaded from Excel")
def load_test_data(context):
    """Load test data from Excel file."""
    try:
        context["test_data"] = load_flight_test_data()
        assert len(context["test_data"]) > 0, "No test data found in Excel"
    except Exception as e:
        pytest.skip(f"Could not load test data: {e}")


@given(parsers.parse('I have a flight search request with origin "{origin}" and destination "{destination}"'))
def set_flight_search_params(context, origin: str, destination: str):
    """Set flight search parameters."""
    context["origin"] = origin
    context["destination"] = destination


@given(parsers.parse('I have a flight search request with origin "{origin}" and empty destination'))
def set_flight_search_params_empty_dest(context, origin: str):
    """Set flight search parameters with empty destination."""
    context["origin"] = origin
    context["destination"] = ""


@when("I perform a flight search")
def perform_flight_search(context):
    """Execute flight search API call."""
    api_client = FlightAPIClient()
    context["api_response"] = api_client.search_flights(
        origin=context["origin"],
        destination=context["destination"]
    )


@then("the search should be successful")
def verify_search_success(context):
    """Verify that search was successful."""
    response = context["api_response"]
    assert response.status_code in [200, 201], \
        f"Search failed with status {response.status_code}"


@then(parsers.parse('the response should contain the destination "{destination}"'))
def verify_destination_in_response(context, destination: str):
    """Verify destination appears in API response."""
    response = context["api_response"]
    data = response.json()
    assert "json" in data, "Response should contain JSON payload"
    assert data["json"]["destination"] == destination, \
        f"Expected destination {destination}, got {data['json']['destination']}"


@then("the API should handle the validation error")
def verify_validation_error(context):
    """Verify API handles missing parameters correctly."""
    response = context["api_response"]
    # API might return 400/422 for validation errors, or accept empty string
    assert response.status_code in [200, 400, 422], \
        f"Unexpected status code: {response.status_code}"


@given("the API client is initialized")
def initialize_api_client(context):
    """Initialize API client."""
    context["api_client"] = FlightAPIClient()


@when("I check the API health status")
def check_api_health(context):
    """Check API health endpoint."""
    response = context["api_client"].health_check()
    context["health_response"] = response


@then("the API should be accessible")
def verify_api_accessible(context):
    """Verify API is accessible."""
    response = context["health_response"]
    assert response.status_code == 200, f"API not accessible: {response.status_code}"


@then("the response status should be 200")
def verify_status_200(context):
    """Verify response status is 200."""
    response = context["health_response"]
    assert response.status_code == 200


# UI Testing Steps (BrowserStack)
REMOTE_URL = "https://hub.browserstack.com/wd/hub"


def _normalize_os(os_name_from_excel: str) -> Dict[str, str]:
    """Normalize OS name for BrowserStack."""
    raw = (os_name_from_excel or "").strip().lower()
    
    if raw in {"windows 11", "win11", "windows11"}:
        return {"os": "Windows", "osVersion": "11"}
    
    if raw.startswith("windows "):
        parts = raw.split()
        if len(parts) >= 2 and parts[1].isdigit():
            return {"os": "Windows", "osVersion": parts[1]}
        return {"os": "Windows", "osVersion": "11"}
    
    if raw.startswith("os x"):
        return {"os": "OS X", "osVersion": raw.replace("os x", "").strip() or "Ventura"}
    
    return {"os": "Windows", "osVersion": "11"}


def _require_env(name: str) -> str:
    """Require environment variable."""
    value = os.getenv(name)
    if not value:
        pytest.skip(f"Missing environment variable {name}. Set BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY")
    return value


def create_driver(browser_name: str, os_name: str) -> webdriver.Remote:
    """Create BrowserStack WebDriver."""
    username = _require_env("BROWSERSTACK_USERNAME")
    access_key = _require_env("BROWSERSTACK_ACCESS_KEY")
    
    os_caps = _normalize_os(os_name)
    bstack_options = {
        "os": os_caps["os"],
        "osVersion": os_caps["osVersion"],
        "projectName": "BDD Flight Search Tests",
        "buildName": "BDD-Testing",
        "sessionName": f"{browser_name} on {os_caps['os']} {os_caps['osVersion']}",
        "userName": username,
        "accessKey": access_key,
    }
    
    browser = browser_name.strip().lower()
    if browser == "chrome":
        options = webdriver.ChromeOptions()
        options.set_capability("browserName", "Chrome")
        options.set_capability("browserVersion", "latest")
        options.set_capability("bstack:options", bstack_options)
    elif browser == "firefox":
        options = webdriver.FirefoxOptions()
        options.set_capability("browserName", "Firefox")
        options.set_capability("browserVersion", "latest")
        options.set_capability("bstack:options", bstack_options)
    else:
        raise ValueError(f"Unsupported browser: {browser_name}")
    
    driver = webdriver.Remote(command_executor=REMOTE_URL, options=options)
    return driver


def _focus_and_type(driver: webdriver.Remote, element, text: str) -> None:
    """Focus element and type text."""
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
    try:
        element.click()
    except Exception:
        driver.execute_script("arguments[0].focus();", element)
    
    try:
        element.clear()
    except Exception:
        pass
    
    element.send_keys(Keys.CONTROL, "a")
    element.send_keys(text)


@given("BrowserStack credentials are configured")
def check_browserstack_credentials(context):
    """Verify BrowserStack credentials are set."""
    username = os.getenv("BROWSERSTACK_USERNAME")
    access_key = os.getenv("BROWSERSTACK_ACCESS_KEY")
    
    if not username or not access_key:
        pytest.skip("BrowserStack credentials not configured. Set BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY")


@given("test data is loaded from Excel file")
def load_ui_test_data(context):
    """Load test data for UI tests."""
    try:
        context["test_data"] = load_flight_test_data()
    except Exception as e:
        pytest.skip(f"Could not load test data: {e}")


@given(parsers.parse('I have a test case with browser "{browser}" and OS "{os_name}"'))
def set_browser_os(context, browser: str, os_name: str):
    """Set browser and OS for test."""
    context["browser"] = browser
    context["os_name"] = os_name


@given(parsers.parse('the test data contains origin "{origin}" and destination "{destination}"'))
def set_test_data_origin_destination(context, origin: str, destination: str):
    """Set origin and destination from test data."""
    context["origin"] = origin
    context["destination"] = destination


@when(parsers.parse('I open the search page in {browser} browser'))
def open_search_page(context, browser: str):
    """Open DuckDuckGo search page in specified browser."""
    driver = create_driver(context["browser"], context["os_name"])
    context["driver"] = driver
    context["wait"] = WebDriverWait(driver, 25)
    
    driver.get("https://duckduckgo.com/")
    driver.maximize_window()


@when(parsers.parse('I search for flights to "{destination}"'))
def search_for_flights(context, destination: str):
    """Perform flight search."""
    driver = context["driver"]
    wait = context["wait"]
    query = f"Flights to {destination}"
    
    for attempt in range(3):
        try:
            search_box = wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "input#searchbox_input"))
            )
            _focus_and_type(driver, search_box, query)
            search_box.send_keys(Keys.ENTER)
            break
        except (ElementNotInteractableException, StaleElementReferenceException):
            if attempt == 2:
                raise
            driver.refresh()


@then("the search results should be displayed")
def verify_search_results(context):
    """Verify search results are displayed."""
    driver = context["driver"]
    wait = context["wait"]
    destination = context["destination"]
    
    # Wait for results to appear
    wait.until(
        lambda d: destination.lower() in d.title.lower() or destination.lower() in d.page_source.lower()
    )


@then("a screenshot should be saved")
def save_screenshot(context):
    """Save screenshot of results."""
    driver = context["driver"]
    browser = context["browser"]
    origin = context.get("origin", "Unknown")
    destination = context["destination"]
    
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_name = f"screenshot_bdd_{browser}_{origin}_{destination}_{ts}.png".replace(" ", "_")
    driver.save_screenshot(out_name)
    context["screenshot"] = out_name
    print(f"Saved screenshot: {out_name}")


@pytest.fixture(autouse=True)
def cleanup_driver(context):
    """Cleanup WebDriver after test."""
    yield
    if "driver" in context:
        try:
            context["driver"].quit()
        except Exception:
            pass


# Explicit scenario bindings for pytest-bdd
@scenario("../features/flight_search.feature", "Search for flights from New York to London")
def test_search_flights_ny_london():
    pass


@scenario("../features/flight_search.feature", "Search for flights from Paris to Berlin")
def test_search_flights_paris_berlin():
    pass


@scenario("../features/flight_search.feature", "Search flights using Excel test data")
def test_search_flights_excel_data():
    pass


@scenario("../features/flight_search.feature", "Flight search with missing destination")
def test_search_flights_missing_destination():
    pass


@scenario("../features/flight_search.feature", "API health check")
def test_api_health_check():
    pass


@scenario("../features/flight_ui_testing.feature", "Search flights in Chrome browser")
def test_ui_chrome_browser():
    pass


@scenario("../features/flight_ui_testing.feature", "Search flights in Firefox browser")
def test_ui_firefox_browser():
    pass


@scenario("../features/flight_ui_testing.feature", "Test flight search across different browsers and routes")
def test_ui_multiple_browsers():
    pass
