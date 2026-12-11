"""Tests for the initial WhatsApp webhook boundary."""

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import app


client = TestClient(app)


def test_whatsapp_verification_returns_challenge(monkeypatch):
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(whatsapp_verify_token=SecretStr("verify-me")),
    )

    response = client.get(
        "/webhooks/whatsapp",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "verify-me",
            "hub.challenge": "challenge-123",
        },
    )

    assert response.status_code == 200
    assert response.text == "challenge-123"


def test_whatsapp_post_receiver_acknowledges_event():
    response = client.post("/webhooks/whatsapp", json={"entry": []})

    assert response.status_code == 200
    assert response.json() == {"status": "received"}
