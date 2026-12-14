from app.core.config import Settings
from app.main import app
from fastapi.testclient import TestClient


def test_linkedin_authorize_requires_configuration(monkeypatch):
    monkeypatch.setattr("app.api.linkedin.get_settings", lambda: Settings())

    response = TestClient(app).get("/integrations/linkedin/authorize?state=state-1")

    assert response.status_code == 503
    assert response.json()["detail"] == "LinkedIn OAuth is not configured"


def test_linkedin_authorize_returns_oauth_url(monkeypatch):
    monkeypatch.setattr(
        "app.api.linkedin.get_settings",
        lambda: Settings(
            linkedin_client_id="client-1",
            linkedin_redirect_uri="http://localhost/callback",
        ),
    )

    response = TestClient(app).get("/integrations/linkedin/authorize?state=state-1")

    assert response.status_code == 200
    assert "client_id=client-1" in response.json()["authorization_url"]
    assert "state=state-1" in response.json()["authorization_url"]


def test_linkedin_authorize_rejects_oversized_state():
    response = TestClient(app).get(f"/integrations/linkedin/authorize?state={'x' * 257}")

    assert response.status_code == 422


def test_linkedin_authorize_rejects_blank_state():
    response = TestClient(app).get("/integrations/linkedin/authorize?state=%20%20%20")

    assert response.status_code == 422
    assert response.json()["detail"] == "State cannot be blank"


def test_linkedin_authorize_requires_state():
    response = TestClient(app).get("/integrations/linkedin/authorize")

    assert response.status_code == 422


def test_linkedin_personal_message_webhook_remains_disabled():
    response = TestClient(app).post("/webhooks/linkedin", content=b"{}")

    assert response.status_code == 501
    assert "personal-message" in response.json()["detail"]


def test_linkedin_authorize_closes_temporary_client(monkeypatch):
    instances = []

    class Client:
        def __init__(self, settings):
            self.closed = False
            instances.append(self)

        def authorization_url(self, state):
            return "https://example.test/oauth"

        async def aclose(self):
            self.closed = True

    monkeypatch.setattr("app.api.linkedin.LinkedInClient", Client)

    response = TestClient(app).get("/integrations/linkedin/authorize?state=state-1")

    assert response.status_code == 200
    assert instances[0].closed
