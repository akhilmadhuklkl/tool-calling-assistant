"""Tests for the LinkedIn capability boundary."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_unsupported_linkedin_webhook_is_explicitly_rejected():
    response = client.post("/webhooks/linkedin", json={"event": "message"})

    assert response.status_code == 501
    assert "not enabled" in response.json()["detail"]
