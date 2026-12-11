"""Local end-to-end tests through the FastAPI HTTP boundary."""

import hashlib
import hmac
import json
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import app


client = TestClient(app)


def load_fixture(name: str) -> bytes:
    return (Path(__file__).parent / "fixtures" / name).read_bytes()


def signature(payload: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def test_whatsapp_signed_webhook_round_trip(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = load_fixture("whatsapp_text_message.json")

    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "received"}


def test_instagram_signed_webhook_round_trip(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = load_fixture("instagram_text_message.json")

    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "received"}


def test_webhook_rejects_tampered_payload(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = load_fixture("whatsapp_text_message.json")

    response = client.post(
        "/webhooks/whatsapp",
        content=payload + b"tampered",
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 403
