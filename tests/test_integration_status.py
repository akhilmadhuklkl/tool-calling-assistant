from app.core.config import Settings
from app.main import app
from fastapi.testclient import TestClient
from pydantic import SecretStr


def test_integration_status_reports_missing_configuration_without_secrets(monkeypatch):
    monkeypatch.setattr("app.api.health.get_settings", lambda: Settings())

    response = TestClient(app).get("/integration-status")

    assert response.status_code == 200
    body = response.json()
    assert body["openai"] == {"configured": False, "missing": ["OPENAI_API_KEY"]}
    assert body["whatsapp"]["configured"] is False
    assert "META_APP_SECRET" in body["whatsapp"]["missing"]
    assert "openai-test" not in response.text
    assert "access-token" not in response.text


def test_integration_status_reports_configured_openai_and_linkedin(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(
            openai_api_key=SecretStr("openai-test"),
            linkedin_client_id="client-id",
            linkedin_client_secret=SecretStr("client-secret"),
            linkedin_redirect_uri="https://example.test/callback",
            linkedin_access_token=SecretStr("access-token"),
        ),
    )

    body = TestClient(app).get("/integration-status").json()

    assert body["openai"] == {"configured": True, "missing": []}
    assert body["linkedin"] == {"configured": True, "missing": []}


def test_integration_status_rejects_blank_credentials(monkeypatch):
    monkeypatch.setattr(
        "app.api.health.get_settings",
        lambda: Settings(
            openai_api_key=SecretStr("   "),
            linkedin_client_id="   ",
            linkedin_client_secret=SecretStr("   "),
            linkedin_redirect_uri="   ",
            linkedin_access_token=SecretStr("   "),
        ),
    )

    body = TestClient(app).get("/integration-status").json()

    assert body["openai"] == {"configured": False, "missing": ["OPENAI_API_KEY"]}
    assert body["linkedin"]["configured"] is False
    assert "LINKEDIN_CLIENT_ID" in body["linkedin"]["missing"]
