"""Tests for the application readiness endpoint."""

from app.core.config import Settings
from app.main import app
from fastapi.testclient import TestClient
from pydantic import SecretStr

client = TestClient(app)


def test_readiness_is_not_ready_without_openai_key(monkeypatch):
    monkeypatch.setattr("app.api.health.get_settings", lambda: Settings())

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready", "missing": ["OPENAI_API_KEY"]}


def test_readiness_is_ready_with_openai_key(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(openai_api_key=SecretStr("test-key")),
    )

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "missing": []}


def test_readiness_rejects_blank_openai_key(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(openai_api_key=SecretStr("   ")),
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["missing"] == ["OPENAI_API_KEY"]
