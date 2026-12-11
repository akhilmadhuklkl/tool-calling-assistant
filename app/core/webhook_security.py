"""Webhook authenticity checks."""

import hashlib
import hmac


def verify_hmac_sha256(
    payload: bytes,
    signature: str,
    secret: str,
    prefix: str = "sha256=",
) -> bool:
    """Verify a hex-encoded HMAC-SHA256 signature in constant time."""

    if not payload or not signature or not secret:
        return False

    expected_digest = hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()
    supplied_digest = signature.removeprefix(prefix)

    if len(supplied_digest) != len(expected_digest):
        return False
    return hmac.compare_digest(expected_digest, supplied_digest)
