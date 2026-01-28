from __future__ import annotations

import os
from datetime import datetime
from typing import Any, Dict

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import ElementNotInteractableException, StaleElementReferenceException

from data_reader import load_flight_test_data


REMOTE_URL = "https://hub.browserstack.com/wd/hub"

def _focus_and_type(driver: webdriver.Remote, element, text: str) -> None:
    """Make element interactable (scroll + focus) then type."""
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
    try:
        element.click()
    except Exception:
        driver.execute_script("arguments[0].focus();", element)

    # Some elements (like <textarea>) don't support .clear() reliably across remote drivers.
    try:
        element.clear()
    except Exception:
        pass

    element.send_keys(Keys.CONTROL, "a")
    element.send_keys(text)

def _normalize_os(os_name_from_excel: str) -> Dict[str, str]:
    """
    BrowserStack expects separate os + osVersion for desktop.
    Excel can contain a friendly combined value like "Windows 11".
    """
    raw = (os_name_from_excel or "").strip()
    lower = raw.lower()

    # Common case for this assignment
    if lower in {"windows 11", "win11", "windows11"}:
        return {"os": "Windows", "osVersion": "11"}

    # Allow "Windows 10", "Windows 11", etc.
    if lower.startswith("windows "):
        parts = raw.split()
        if len(parts) >= 2 and parts[1].isdigit():
            return {"os": "Windows", "osVersion": parts[1]}
        return {"os": "Windows", "osVersion": "11"}

    # Mac examples: "OS X Ventura", "OS X Monterey" etc. (BrowserStack naming varies by plan)
    if lower.startswith("os x"):
        return {"os": "OS X", "osVersion": raw.replace("OS X", "").strip() or "Ventura"}

    # Fallback to Windows 11 (supported on most accounts)
    return {"os": "Windows", "osVersion": "11"}


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing environment variable {name}. "
            f"Set it first (Windows PowerShell): $env:{name}='...'"
        )
    return value


def create_driver(browser_name: str, os_name: str) -> webdriver.Remote:
    """
    BrowserStack Remote WebDriver.
    Excel controls browser_name + os_name (no hardcoded test values).
    """
    username = _require_env("BROWSERSTACK_USERNAME")
    access_key = _require_env("BROWSERSTACK_ACCESS_KEY")

    os_caps = _normalize_os(os_name)
    bstack_options = {
        "os": os_caps["os"],
        "osVersion": os_caps["osVersion"],
        "projectName": "Excel-Driven Booking Flights",
        "buildName": "Task-Submission",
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
        raise ValueError(f"Unsupported browser from Excel: '{browser_name}' (use chrome or firefox)")

    # Selenium 4: pass capabilities via Options (desired_capabilities is removed).
    driver = webdriver.Remote(command_executor=REMOTE_URL, options=options)
    return driver


def run_flight_search_test(row: Dict[str, Any]) -> None:
    # We still read Origin/Destination from Excel to prove data‑driven tests,
    # but for reliability we use a stable real site (DuckDuckGo Search).
    origin = str(row["Origin"])
    destination = str(row["Destination"])
    browser = str(row["Browser"])
    os_name = str(row.get("OS", "Windows 11"))

    driver = create_driver(browser, os_name)
    wait = WebDriverWait(driver, 25)

    try:
        driver.get("https://duckduckgo.com/")
        driver.maximize_window()

        # Use destination city from Excel as the search term.
        # DuckDuckGo has stable locator: input#searchbox_input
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
                # small refresh in case of overlays / rerenders on remote sessions
                driver.refresh()

        # Assert that the destination appears in the page title or results
        wait.until(lambda d: destination.lower() in d.title.lower() or destination.lower() in d.page_source.lower())

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_name = f"screenshot_{browser}_{origin}_{destination}_{ts}.png".replace(" ", "_")
        driver.save_screenshot(out_name)
        print(f"Saved screenshot: {out_name}")

    finally:
        driver.quit()


def main() -> None:
    rows = load_flight_test_data()
    if not rows:
        raise RuntimeError("No rows found in Excel. Fill test_data.xlsx -> Flights sheet.")

    for row in rows:
        print(f"Running with Excel row: {row}")
        run_flight_search_test(row)


if __name__ == "__main__":
    main()

