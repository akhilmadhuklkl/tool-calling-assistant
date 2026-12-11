"""WhatsApp Business Cloud API webhook routes."""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse

from app.core.config import Settings, get_settings


router = APIRouter(prefix="/webhooks/whatsapp", tags=["whatsapp"])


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
async def receive_whatsapp_webhook(request: Request) -> dict[str, str]:
    """Receive a WhatsApp event before signature validation and parsing."""

    await request.body()
    return {"status": "received"}
