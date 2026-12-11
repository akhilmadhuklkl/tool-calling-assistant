"""Tests for safe diagnostics output."""

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import app


def test_diagnostics_excludes_secrets(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(
            openai_api_key=SecretStr("should-not-appear"),
            app_environment="test",
        ),
    )

    response = TestClient(app).get("/diagnostics")
    payload = response.json()

    assert response.status_code == 200
    assert payload["environment"] == "test"
    assert payload["max_agent_steps"] == 5
    assert "openai_api_key" not in payload
    assert "should-not-appear" not in response.text
