"""Tests for approved LinkedIn client capabilities."""

import httpx
import pytest
from app.channels.linkedin_client import LinkedInClient
from app.core.config import Settings
from pydantic import SecretStr


def test_authorization_url_contains_required_oauth_parameters():
    client = LinkedInClient(
        Settings(
            linkedin_client_id="client-1",
            linkedin_redirect_uri="http://localhost/callback",
        )
    )

    url = client.authorization_url("state-123")

    assert "client_id=client-1" in url
    assert "state=state-123" in url
    assert "w_member_social" in url


@pytest.mark.parametrize("state", ["", "   ", "x" * 257])
def test_authorization_url_rejects_invalid_state(state):
    client = LinkedInClient(
        Settings(
            linkedin_client_id="client-1",
            linkedin_redirect_uri="http://localhost/callback",
        )
    )

    with pytest.raises(ValueError, match="state"):
        client.authorization_url(state)


@pytest.mark.parametrize(
    "settings",
    [
        Settings(linkedin_client_id="   ", linkedin_redirect_uri="http://localhost/callback"),
        Settings(linkedin_client_id="client-1", linkedin_redirect_uri="   "),
    ],
)
def test_authorization_url_rejects_blank_oauth_configuration(settings):
    client = LinkedInClient(settings)

    with pytest.raises(ValueError, match="client ID and redirect URI"):
        client.authorization_url("state-123")


@pytest.mark.asyncio
async def test_publish_requires_explicit_confirmation():
    client = LinkedInClient(
        Settings(linkedin_access_token=SecretStr("access-token"))
    )

    with pytest.raises(PermissionError, match="confirmation"):
        await client.publish_text("urn:li:person:1", "Draft post")


@pytest.mark.asyncio
async def test_publish_rejects_blank_access_token():
    client = LinkedInClient(Settings(linkedin_access_token=SecretStr("   ")))

    with pytest.raises(ValueError, match="access token"):
        await client.publish_text("urn:li:person:1", "Approved post", confirmed=True)


@pytest.mark.asyncio
async def test_publish_rejects_blank_author_or_text():
    client = LinkedInClient(
        Settings(linkedin_access_token=SecretStr("access-token"))
    )

    with pytest.raises(ValueError, match="author URN and post text"):
        await client.publish_text(" ", "Approved post", confirmed=True)
    with pytest.raises(ValueError, match="author URN and post text"):
        await client.publish_text("urn:li:person:1", " ", confirmed=True)
    with pytest.raises(ValueError, match="author URN and post text"):
        await client.publish_text("x" * 513, "Approved post", confirmed=True)
    with pytest.raises(ValueError, match="author URN and post text"):
        await client.publish_text("urn:li:person:1", "x" * 10_001, confirmed=True)


@pytest.mark.asyncio
async def test_exchange_code_builds_token_request():
    captured = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["body"] = request.content.decode()
        return httpx.Response(200, json={"access_token": "token-1"})

    client = LinkedInClient(
        Settings(
            linkedin_client_id="client-1",
            linkedin_client_secret=SecretStr("secret-1"),
            linkedin_redirect_uri="http://localhost/callback",
        ),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    result = await client.exchange_code("code-1")

    assert result["access_token"] == "token-1"
    assert captured["url"] == "https://www.linkedin.com/oauth/v2/accessToken"
    assert "code=code-1" in captured["body"]


@pytest.mark.asyncio
async def test_exchange_code_requires_code_and_credentials():
    client = LinkedInClient(Settings())

    with pytest.raises(ValueError, match="authorization code"):
        await client.exchange_code(" ")
    with pytest.raises(ValueError, match="authorization code"):
        await client.exchange_code("x" * 2049)

    with pytest.raises(ValueError, match="client credentials"):
        await client.exchange_code("code-1")

    configured_client = LinkedInClient(
        Settings(
            linkedin_client_id="client-1",
            linkedin_client_secret=SecretStr("secret-1"),
        )
    )
    with pytest.raises(ValueError, match="redirect URI"):
        await configured_client.exchange_code("code-1")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "settings, message",
    [
        (Settings(linkedin_client_id="   ", linkedin_client_secret=SecretStr("secret-1"), linkedin_redirect_uri="http://localhost/callback"), "client credentials"),
        (Settings(linkedin_client_id="client-1", linkedin_client_secret=SecretStr("   "), linkedin_redirect_uri="http://localhost/callback"), "client credentials"),
        (Settings(linkedin_client_id="client-1", linkedin_client_secret=SecretStr("secret-1"), linkedin_redirect_uri="   "), "redirect URI"),
    ],
)
async def test_exchange_code_rejects_blank_credentials(settings, message):
    client = LinkedInClient(settings)

    with pytest.raises(ValueError, match=message):
        await client.exchange_code("code-1")


@pytest.mark.asyncio
async def test_exchange_code_raises_for_provider_failure():
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "invalid_grant"})

    client = LinkedInClient(
        Settings(
            linkedin_client_id="client-1",
            linkedin_client_secret=SecretStr("secret-1"),
            linkedin_redirect_uri="http://localhost/callback",
        ),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    with pytest.raises(httpx.HTTPStatusError):
        await client.exchange_code("code-1")


@pytest.mark.asyncio
async def test_exchange_code_rejects_response_without_access_token():
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"token_type": "Bearer"})

    client = LinkedInClient(
        Settings(
            linkedin_client_id="client-1",
            linkedin_client_secret=SecretStr("secret-1"),
            linkedin_redirect_uri="http://localhost/callback",
        ),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    with pytest.raises(ValueError, match="access token"):
        await client.exchange_code("code-1")


@pytest.mark.asyncio
async def test_publish_text_builds_linkedin_payload():
    captured = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        captured["authorization"] = request.headers["Authorization"]
        captured["json"] = request.read().decode()
        return httpx.Response(201, json={"id": "urn:li:share:1"})

    client = LinkedInClient(
        Settings(linkedin_access_token=SecretStr("access-token")),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    result = await client.publish_text("urn:li:person:1", "Approved post", confirmed=True)

    assert result["id"] == "urn:li:share:1"
    assert captured["authorization"] == "Bearer access-token"
    assert "Approved post" in captured["json"]


@pytest.mark.asyncio
async def test_publish_text_rejects_non_object_api_response():
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(201, json=[])

    client = LinkedInClient(
        Settings(linkedin_access_token=SecretStr("access-token")),
        http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
    )

    with pytest.raises(ValueError, match="JSON object"):
        await client.publish_text("urn:li:person:1", "Approved post", confirmed=True)


@pytest.mark.asyncio
async def test_aclose_does_not_close_injected_http_client():
    http_client = httpx.AsyncClient()
    client = LinkedInClient(Settings(), http_client=http_client)

    await client.aclose()

    assert not http_client.is_closed
    await http_client.aclose()


@pytest.mark.asyncio
async def test_context_manager_closes_owned_http_client():
    async with LinkedInClient(Settings()) as client:
        owned_client = client.http_client

    assert owned_client.is_closed
