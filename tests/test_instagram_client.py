"""Tests for the Instagram response client."""

import httpx
import pytest
from app.channels.instagram_client import InstagramClient
from app.core.config import Settings
from app.models.messages import Platform
from app.models.responses import OutgoingResponse
from pydantic import SecretStr


@pytest.mark.asyncio
async def test_send_text_builds_instagram_payload():
    captured = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers["Authorization"]
        captured["json"] = request.read().decode()
        return httpx.Response(200, json={"message_id": "ig-response-1"})

    client = InstagramClient(
        Settings(
            instagram_access_token=SecretStr("access-token"),
            instagram_account_id="instagram-account-1",
        ),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    response = OutgoingResponse(
        platform=Platform.INSTAGRAM,
        conversation_id="instagram-account-1:user-1",
        recipient_id="user-1",
        text="Hello from Instagram",
    )

    result = await client.send_text(response)

    assert result["message_id"] == "ig-response-1"
    assert captured["url"].endswith("/v27.0/instagram-account-1/messages")
    assert captured["authorization"] == "Bearer access-token"
    assert '"id":"user-1"' in captured["json"]


@pytest.mark.asyncio
async def test_send_text_requires_credentials():
    client = InstagramClient(Settings())
    response = OutgoingResponse(
        platform=Platform.INSTAGRAM,
        conversation_id="conversation-1",
        recipient_id="user-1",
        text="Hello",
    )

    with pytest.raises(ValueError, match="Instagram access token"):
        await client.send_text(response)

    blank_client = InstagramClient(Settings(instagram_access_token=SecretStr("   "), instagram_account_id="account-1"))
    with pytest.raises(ValueError, match="Instagram access token"):
        await blank_client.send_text(response)


@pytest.mark.asyncio
async def test_aclose_does_not_close_injected_http_client():
    http_client = httpx.AsyncClient()
    client = InstagramClient(Settings(), http_client=http_client)

    await client.aclose()

    assert not http_client.is_closed
    await http_client.aclose()


@pytest.mark.asyncio
async def test_context_manager_closes_owned_http_client():
    async with InstagramClient(Settings()) as client:
        owned_client = client.http_client

    assert owned_client.is_closed


@pytest.mark.asyncio
async def test_send_text_rejects_non_object_api_response():
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[])

    client = InstagramClient(
        Settings(
            instagram_access_token=SecretStr("access-token"),
            instagram_account_id="instagram-account-1",
        ),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )
    response = OutgoingResponse(
        platform=Platform.INSTAGRAM,
        conversation_id="instagram-account-1:user-1",
        recipient_id="user-1",
        text="Hello",
    )

    with pytest.raises(ValueError, match="JSON object"):
        await client.send_text(response)
