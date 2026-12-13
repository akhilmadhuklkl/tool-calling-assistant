"""Tests for safe diagnostics output."""

from app.core.config import Settings
from app.main import app
from fastapi.testclient import TestClient
from pydantic import SecretStr


def test_diagnostics_excludes_secrets(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(
            openai_api_key=SecretStr("should-not-appear"),
            app_environment="test",
            channel_http_timeout_seconds=4.5,
            model_http_timeout_seconds=45,
            model_max_retries=4,
            model_max_response_chars=20_000,
            tool_max_result_chars=30_000,
            conversation_max_turns=40,
            conversation_max_chars=80_000,
            webhook_max_body_bytes=2_000_000,
        ),
    )

    response = TestClient(app).get("/diagnostics")
    payload = response.json()

    assert response.status_code == 200
    assert payload["environment"] == "test"
    assert payload["max_agent_steps"] == 5
    assert payload["channel_http_timeout_seconds"] == 4.5
    assert payload["model_http_timeout_seconds"] == 45
    assert payload["model_max_retries"] == 4
    assert payload["model_max_response_chars"] == 20_000
    assert payload["tool_max_result_chars"] == 30_000
    assert payload["conversation_max_turns"] == 40
    assert payload["conversation_max_chars"] == 80_000
    assert payload["webhook_max_body_bytes"] == 2_000_000
    assert "openai_api_key" not in payload
    assert "should-not-appear" not in response.text
