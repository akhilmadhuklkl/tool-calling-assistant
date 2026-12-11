"""Tests for webhook signature verification."""

import hashlib
import hmac

from app.core.webhook_security import verify_hmac_sha256


def signed_payload(payload: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def test_valid_signature_is_accepted():
    payload = b'{"message":"hello"}'

    assert verify_hmac_sha256(payload, signed_payload(payload, "secret"), "secret") is True


def test_invalid_signature_is_rejected():
    assert verify_hmac_sha256(b"payload", "sha256=invalid", "secret") is False


def test_wrong_secret_is_rejected():
    payload = b"payload"

    assert verify_hmac_sha256(payload, signed_payload(payload, "secret"), "wrong") is False


def test_missing_signature_inputs_are_rejected():
    assert verify_hmac_sha256(b"payload", "", "secret") is False
    assert verify_hmac_sha256(b"", "signature", "secret") is False
