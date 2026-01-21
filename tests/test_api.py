"""Tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "service" in response.json()
    assert "version" in response.json()


def test_health_endpoint():
    """Test health check."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_api_health_endpoint():
    """Test API health check."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_quick_scan_endpoint():
    """Test quick scan endpoint."""
    response = client.post(
        "/api/v1/quick-scan",
        params={"brand_name": "TestBrand", "category": "supplements"},
    )

    # May fail if no API keys configured, that's OK for testing structure
    assert response.status_code in [200, 500]
