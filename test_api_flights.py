"""
API Testing for Flight Search
Tests flight search APIs using requests library.
Can be run with pytest or used as Postman alternative.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List

import pytest
import requests
from data_reader import load_flight_test_data


# Base URL for testing - using a public API or mock service
# For demonstration, using httpbin.org for HTTP testing
# In real scenario, replace with actual flight booking API
BASE_URL = os.getenv("FLIGHT_API_BASE_URL", "https://httpbin.org")


class FlightAPIClient:
    """Client for flight search API operations."""

    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })

    def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: str | None = None
    ) -> requests.Response:
        """
        Search for flights from origin to destination.
        Using httpbin.org/post for demonstration (echoes request back).
        In production, replace with actual flight API endpoint.
        """
        endpoint = f"{self.base_url}/post"
        payload = {
            "origin": origin,
            "destination": destination,
            "departure_date": departure_date,
            "passengers": 1
        }
        return self.session.post(endpoint, json=payload, timeout=10)

    def get_flight_details(self, flight_id: str) -> requests.Response:
        """Get details for a specific flight."""
        endpoint = f"{self.base_url}/get"
        params = {"flight_id": flight_id}
        return self.session.get(endpoint, params=params, timeout=10)

    def health_check(self) -> requests.Response:
        """Check API health/status."""
        endpoint = f"{self.base_url}/status/200"
        return self.session.get(endpoint, timeout=5)


@pytest.fixture
def api_client() -> FlightAPIClient:
    """Fixture providing API client instance."""
    return FlightAPIClient()


@pytest.fixture
def flight_test_data() -> List[Dict[str, Any]]:
    """Load test data from Excel."""
    try:
        return load_flight_test_data()
    except Exception as e:
        pytest.skip(f"Could not load test data: {e}")


class TestFlightAPISearch:
    """Test suite for flight search API."""

    def test_api_health_check(self, api_client: FlightAPIClient):
        """Test that API is accessible."""
        response = api_client.health_check()
        assert response.status_code == 200, f"API health check failed: {response.status_code}"

    def test_search_flights_success(self, api_client: FlightAPIClient):
        """Test successful flight search request."""
        response = api_client.search_flights(
            origin="New York",
            destination="London",
            departure_date="2025-12-10"
        )
        
        assert response.status_code in [200, 201], \
            f"Expected 200/201, got {response.status_code}"
        
        data = response.json()
        # httpbin echoes the request, so verify payload was received
        assert "json" in data, "Response should contain JSON payload"
        assert data["json"]["origin"] == "New York"
        assert data["json"]["destination"] == "London"

    def test_search_flights_missing_parameters(self, api_client: FlightAPIClient):
        """Test flight search with missing required parameters."""
        # Test with missing destination
        response = api_client.search_flights(origin="New York", destination="")
        
        # API should handle validation (httpbin will accept, but real API might return 400)
        assert response.status_code in [200, 400, 422], \
            f"Expected validation error or success, got {response.status_code}"

    @pytest.mark.parametrize("origin,destination", [
        ("New York", "London"),
        ("Paris", "Berlin"),
        ("Tokyo", "Seoul"),
    ])
    def test_search_flights_multiple_routes(
        self,
        api_client: FlightAPIClient,
        origin: str,
        destination: str
    ):
        """Test flight search with multiple route combinations."""
        response = api_client.search_flights(
            origin=origin,
            destination=destination
        )
        
        assert response.status_code in [200, 201], \
            f"Search failed for {origin} -> {destination}: {response.status_code}"
        
        data = response.json()
        assert data["json"]["origin"] == origin
        assert data["json"]["destination"] == destination

    def test_search_flights_from_excel_data(
        self,
        api_client: FlightAPIClient,
        flight_test_data: List[Dict[str, Any]]
    ):
        """Test flight search using data from Excel file."""
        for row in flight_test_data:
            origin = str(row.get("Origin", ""))
            destination = str(row.get("Destination", ""))
            
            if not origin or not destination:
                continue
            
            response = api_client.search_flights(
                origin=origin,
                destination=destination
            )
            
            assert response.status_code in [200, 201], \
                f"Failed for {origin} -> {destination}: {response.status_code}"
            
            data = response.json()
            assert data["json"]["origin"] == origin
            assert data["json"]["destination"] == destination

    def test_get_flight_details(self, api_client: FlightAPIClient):
        """Test retrieving flight details by ID."""
        response = api_client.get_flight_details("FL123")
        
        assert response.status_code == 200, \
            f"Failed to get flight details: {response.status_code}"

    def test_api_response_time(self, api_client: FlightAPIClient):
        """Test that API responds within acceptable time."""
        import time
        start = time.time()
        response = api_client.health_check()
        elapsed = time.time() - start
        
        assert response.status_code == 200
        assert elapsed < 5.0, f"API response too slow: {elapsed:.2f}s"

    def test_api_response_format(self, api_client: FlightAPIClient):
        """Test that API returns valid JSON."""
        response = api_client.search_flights("NYC", "LON")
        
        assert response.status_code in [200, 201]
        assert response.headers.get("Content-Type", "").startswith("application/json")
        
        # Should be valid JSON
        try:
            data = response.json()
            assert isinstance(data, dict)
        except json.JSONDecodeError:
            pytest.fail("Response is not valid JSON")


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
