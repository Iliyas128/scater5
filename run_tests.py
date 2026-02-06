"""
Helper script to run different test suites.
"""

from __future__ import annotations

import sys
import subprocess


def run_api_tests():
    """Run API tests."""
    print("=" * 60)
    print("Running API Tests")
    print("=" * 60)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "test_api_flights.py", "-v", "--tb=short"],
        cwd="."
    )
    return result.returncode == 0


def run_bdd_api_tests():
    """Run BDD API tests."""
    print("=" * 60)
    print("Running BDD API Tests (flight_search.feature)")
    print("=" * 60)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "features/flight_search.feature", "-v", "--tb=short"],
        cwd="."
    )
    return result.returncode == 0


def run_bdd_ui_tests():
    """Run BDD UI tests (requires BrowserStack credentials)."""
    print("=" * 60)
    print("Running BDD UI Tests (flight_ui_testing.feature)")
    print("=" * 60)
    print("Note: Requires BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "features/flight_ui_testing.feature", "-v", "--tb=short"],
        cwd="."
    )
    return result.returncode == 0


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("Running All Tests")
    print("=" * 60)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v", "--tb=short", "--html=full_report.html", "--self-contained-html"],
        cwd="."
    )
    return result.returncode == 0


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        test_type = sys.argv[1].lower()
        
        if test_type == "api":
            success = run_api_tests()
        elif test_type == "bdd-api":
            success = run_bdd_api_tests()
        elif test_type == "bdd-ui":
            success = run_bdd_ui_tests()
        elif test_type == "all":
            success = run_all_tests()
        else:
            print(f"Unknown test type: {test_type}")
            print("Usage: py run_tests.py [api|bdd-api|bdd-ui|all]")
            sys.exit(1)
    else:
        print("Usage: py run_tests.py [api|bdd-api|bdd-ui|all]")
        print("\nOptions:")
        print("  api      - Run API tests only")
        print("  bdd-api  - Run BDD API tests only")
        print("  bdd-ui   - Run BDD UI tests (requires BrowserStack)")
        print("  all      - Run all tests")
        sys.exit(0)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
