"""Local end-to-end tests through the FastAPI HTTP boundary."""

import hashlib
import hmac
from pathlib import Path

from app.core.config import Settings
from app.main import app
from fastapi.testclient import TestClient
from pydantic import SecretStr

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


def test_whatsapp_signed_webhook_can_dispatch_to_service(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )

    class Service:
        async def process(self, event):
            assert event["entry"][0]["id"] == "business-account-1"
            return {"received": 1, "processed": 1}

    app.state.whatsapp_service = Service()
    payload = load_fixture("whatsapp_text_message.json")

    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    app.state.whatsapp_service = None
    assert response.status_code == 200
    assert response.json() == {"status": "processed", "received": 1, "processed": 1}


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


def test_instagram_signed_webhook_can_dispatch_to_service(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )

    class Service:
        async def process(self, event):
            assert event["entry"][0]["id"] == "instagram-account-1"
            return {"received": 1, "processed": 1}

    app.state.instagram_service = Service()
    payload = load_fixture("instagram_text_message.json")

    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    app.state.instagram_service = None
    assert response.status_code == 200
    assert response.json() == {"status": "processed", "received": 1, "processed": 1}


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


def test_signed_whatsapp_webhook_rejects_malformed_json(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = b"not-json"

    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 400


def test_signed_instagram_webhook_rejects_malformed_json(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = b"not-json"

    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 400


def test_signed_whatsapp_webhook_rejects_non_object_json(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = b"[]"

    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 400


def test_signed_instagram_webhook_rejects_non_object_json(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )
    payload = b"[]"

    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 400


def test_signed_whatsapp_webhook_rejects_oversized_payload(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret), webhook_max_body_bytes=1024),
    )
    payload = b"x" * 1025

    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 413


def test_signed_instagram_webhook_rejects_oversized_payload(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret), webhook_max_body_bytes=1024),
    )
    payload = b"x" * 1025

    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )

    assert response.status_code == 413


def test_signed_whatsapp_webhook_hides_processing_failure(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.whatsapp.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )

    class Service:
        async def process(self, event):
            raise RuntimeError("internal provider secret")

    app.state.whatsapp_service = Service()
    payload = load_fixture("whatsapp_text_message.json")
    response = client.post(
        "/webhooks/whatsapp",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )
    app.state.whatsapp_service = None

    assert response.status_code == 503
    assert "internal provider secret" not in response.text


def test_signed_instagram_webhook_hides_processing_failure(monkeypatch):
    secret = "local-meta-secret"
    monkeypatch.setattr(
        "app.api.instagram.get_settings",
        lambda: Settings(meta_app_secret=SecretStr(secret)),
    )

    class Service:
        async def process(self, event):
            raise RuntimeError("internal provider secret")

    app.state.instagram_service = Service()
    payload = load_fixture("instagram_text_message.json")
    response = client.post(
        "/webhooks/instagram",
        content=payload,
        headers={"X-Hub-Signature-256": signature(payload, secret)},
    )
    app.state.instagram_service = None

    assert response.status_code == 503
    assert "internal provider secret" not in response.text
