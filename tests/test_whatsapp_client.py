"""Tests for the WhatsApp response client."""

import httpx
import pytest
from pydantic import SecretStr

from app.channels.whatsapp_client import WhatsAppClient
from app.core.config import Settings
from app.models.messages import Platform
from app.models.responses import OutgoingResponse


@pytest.mark.asyncio
async def test_send_text_builds_whatsapp_payload():
    captured = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers["Authorization"]
        captured["json"] = request.read().decode()
        return httpx.Response(200, json={"messages": [{"id": "wamid-response"}]})

    client = WhatsAppClient(
        Settings(
            whatsapp_access_token=SecretStr("access-token"),
            whatsapp_phone_number_id="phone-1",
        ),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    response = OutgoingResponse(
        platform=Platform.WHATSAPP,
        conversation_id="phone-1:user-1",
        recipient_id="user-1",
        text="Hello from the assistant",
    )

    result = await client.send_text(response)

    assert result["messages"][0]["id"] == "wamid-response"
    assert captured["url"].endswith("/v27.0/phone-1/messages")
    assert captured["authorization"] == "Bearer access-token"
    assert '"to":"user-1"' in captured["json"]


@pytest.mark.asyncio
async def test_send_text_requires_credentials():
    client = WhatsAppClient(Settings())
    response = OutgoingResponse(
        platform=Platform.WHATSAPP,
        conversation_id="conversation-1",
        recipient_id="user-1",
        text="Hello",
    )

    with pytest.raises(ValueError, match="WhatsApp access token"):
        await client.send_text(response)
