import httpx
from app.main import app
from fastapi.testclient import TestClient


def test_linkedin_share_requires_confirmation():
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "urn:li:person:1", "text": "Hello"},
    )

    assert response.status_code == 400
    assert "confirmation" in response.json()["detail"]


def test_linkedin_share_requires_configured_client():
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "urn:li:person:1", "text": "Hello", "confirmed": True},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "LinkedIn sharing is not configured"


def test_linkedin_share_rejects_empty_content():
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "", "text": "", "confirmed": True},
    )

    assert response.status_code == 422


def test_linkedin_share_rejects_oversized_content():
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "urn:li:person:1", "text": "x" * 10_001, "confirmed": True},
    )

    assert response.status_code == 422


def test_linkedin_share_rejects_oversized_author_urn():
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "x" * 513, "text": "Hello", "confirmed": True},
    )

    assert response.status_code == 422


def test_linkedin_share_rejects_blank_content():
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "  ", "text": "   ", "confirmed": True},
    )

    assert response.status_code == 422


def test_linkedin_share_uses_injected_client():
    class Client:
        async def publish_text(self, author_urn, text, confirmed):
            assert confirmed is True
            return {"id": "share-1"}

    app.state.linkedin_client = Client()
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "urn:li:person:1", "text": "Hello", "confirmed": True},
    )
    app.state.linkedin_client = None

    assert response.status_code == 200
    assert response.json() == {"id": "share-1"}


def test_linkedin_share_hides_provider_failure():
    class Client:
        async def publish_text(self, author_urn, text, confirmed):
            raise httpx.ConnectError("provider secret")

    app.state.linkedin_client = Client()
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "urn:li:person:1", "text": "Hello", "confirmed": True},
    )
    app.state.linkedin_client = None

    assert response.status_code == 503
    assert response.json()["detail"] == "LinkedIn sharing is temporarily unavailable"
    assert "provider secret" not in response.text


def test_linkedin_share_hides_unexpected_failure():
    class Client:
        async def publish_text(self, author_urn, text, confirmed):
            raise RuntimeError("internal secret")

    app.state.linkedin_client = Client()
    response = TestClient(app).post(
        "/integrations/linkedin/share",
        json={"author_urn": "urn:li:person:1", "text": "Hello", "confirmed": True},
    )
    app.state.linkedin_client = None

    assert response.status_code == 503
    assert "internal secret" not in response.text
