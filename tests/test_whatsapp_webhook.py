"""Tests for the initial WhatsApp webhook boundary."""

import hashlib
import hmac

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


def test_whatsapp_post_receiver_acknowledges_event(monkeypatch):
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr("app-secret")),
    )
    payload = b'{"entry":[]}'
    signature = hmac.new(b"app-secret", payload, hashlib.sha256).hexdigest()

    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": f"sha256={signature}"},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "received"}


def test_whatsapp_post_rejects_invalid_signature(monkeypatch):
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr("app-secret")),
    )

    response = client.post(
        "/webhooks/whatsapp",
        content=b'{"entry":[]}',
        headers={"X-Hub-Signature-256": "sha256=invalid"},
    )

    assert response.status_code == 403
