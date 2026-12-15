"""API-level tests for health and readiness endpoints."""

from app.core.config import Settings
from app.main import app
from fastapi.testclient import TestClient
from pydantic import SecretStr

client = TestClient(app)


def test_health_endpoint_is_independent_of_configuration(monkeypatch):
    monkeypatch.setattr("app.api.health.get_settings", lambda: Settings())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/json")
    assert response.json() == {"status": "ok"}


def test_readiness_endpoint_reports_missing_configuration(monkeypatch):
    monkeypatch.setattr("app.api.health.get_settings", lambda: Settings())

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert "GEMINI_API_KEY" in response.json()["missing"]


def test_readiness_endpoint_reports_ready_configuration(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(gemini_api_key=SecretStr("local-test-key")),
    )

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "missing": []}


def test_diagnostics_reports_available_tools_without_secrets():
    response = client.get("/diagnostics")

    assert response.status_code == 200
    assert response.json()["available_tools"] == [
        "document_search",
        "github_project",
        "task_management",
    ]
    assert "GEMINI_API_KEY" not in response.text
