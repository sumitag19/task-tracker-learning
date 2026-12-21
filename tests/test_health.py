"""Tests for the /health endpoint."""

from fastapi.testclient import TestClient

from app.main import app

# TestClient calls the app in-process: no server needs to be running.
client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}
