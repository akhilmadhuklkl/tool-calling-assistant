"""WhatsApp Business Cloud API webhook routes."""

import json

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse

from app.core.config import Settings, get_settings
from app.core.logging_config import get_logger
from app.core.webhook_security import verify_hmac_sha256

router = APIRouter(prefix="/webhooks/whatsapp", tags=["whatsapp"])
logger = get_logger(__name__)


@router.get("", response_class=PlainTextResponse)
async def verify_whatsapp_webhook(
    hub_mode: str = Query(alias="hub.mode"),
    hub_verify_token: str = Query(alias="hub.verify_token"),
    hub_challenge: str = Query(alias="hub.challenge"),
    settings: Settings | None = None,
) -> str:
    """Complete Meta's webhook verification handshake."""

    configured_settings = settings or get_settings()
    expected_token = configured_settings.whatsapp_verify_token
    if (
        hub_mode != "subscribe"
        or expected_token is None
        or not expected_token
        or expected_token.get_secret_value() != hub_verify_token
    ):
        raise HTTPException(status_code=403, detail="Webhook verification failed")
    return hub_challenge


@router.post("")
async def receive_whatsapp_webhook(request: Request) -> dict[str, object]:
    """Validate and acknowledge a WhatsApp webhook event."""

    payload = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")
    settings = get_settings()
    if len(payload) > settings.webhook_max_body_bytes:
        raise HTTPException(status_code=413, detail="Webhook payload is too large")
    if (
        settings.meta_app_secret is None
        or not verify_hmac_sha256(
            payload,
            signature,
            settings.meta_app_secret.get_secret_value(),
        )
    ):
        raise HTTPException(status_code=403, detail="Webhook signature validation failed")
    try:
        event = json.loads(payload)
    except json.JSONDecodeError as error:
        raise HTTPException(status_code=400, detail="Webhook payload must be valid JSON") from error

    if not isinstance(event, dict):
        raise HTTPException(status_code=400, detail="Webhook payload must be a JSON object")

    service = getattr(request.app.state, "whatsapp_service", None)
    if service is None:
        return {"status": "received"}

    try:
        counts = await service.process(event)
    except Exception:  # noqa: BLE001 - webhook boundary hides internal details
        logger.error("whatsapp_webhook_processing_failed")
        raise HTTPException(status_code=503, detail="Webhook processing is temporarily unavailable") from None
    return {"status": "processed", **counts}
