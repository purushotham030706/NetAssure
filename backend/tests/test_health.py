"""Tests for backend health check endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_returns_ok():
    """Verify GET /health returns status: ok."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app"] == "NetAssure"
    assert "version" in data


def test_root_returns_operational():
    """Verify GET / returns operational status."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "NetAssure"
    assert data["status"] == "operational"
