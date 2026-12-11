"""Tests for the Instagram webhook boundary."""

import hashlib
import hmac

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import app


client = TestClient(app)


def test_instagram_verification_returns_challenge(monkeypatch):
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(instagram_verify_token=SecretStr("instagram-verify")),
    )

    response = client.get(
        "/webhooks/instagram",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "instagram-verify",
            "hub.challenge": "challenge-456",
        },
    )

    assert response.status_code == 200
    assert response.text == "challenge-456"


def test_instagram_post_requires_valid_signature(monkeypatch):
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr("app-secret")),
    )
    payload = b'{"entry":[]}'
    signature = hmac.new(b"app-secret", payload, hashlib.sha256).hexdigest()

    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": f"sha256={signature}"},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "received"}


def test_instagram_post_rejects_invalid_signature(monkeypatch):
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr("app-secret")),
    )

    response = client.post(
        "/webhooks/instagram",
        content=b'{"entry":[]}',
        headers={"X-Hub-Signature-256": "sha256=invalid"},
    )

    assert response.status_code == 403


def test_instagram_post_rejects_missing_app_secret(monkeypatch):
    monkeypatch.setattr("app.api.instagram.get_settings", lambda: Settings())

    response = client.post(
        "/webhooks/instagram",
        content=b'{"entry":[]}',
        headers={"X-Hub-Signature-256": "sha256=anything"},
    )

    assert response.status_code == 403
