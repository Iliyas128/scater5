"""
Pytest configuration and shared fixtures.
"""

from __future__ import annotations

import pytest


def pytest_configure(config):
    """Configure pytest for BDD tests."""
    # Add custom markers if needed
    config.addinivalue_line(
        "markers", "api: API tests"
    )
    config.addinivalue_line(
        "markers", "ui: UI tests with BrowserStack"
    )
    config.addinivalue_line(
        "markers", "bdd: BDD tests"
    )
