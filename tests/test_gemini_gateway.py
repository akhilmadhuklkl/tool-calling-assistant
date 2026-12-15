import pytest
from app.core.config import Settings
from app.models.messages import IncomingMessage, Platform
from app.services.model_gateway import GeminiModelGateway, ModelGatewayError


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeHttpClient:
    def __init__(self, payload):
        self.payload = payload
        self.request = None

    async def post(self, *args, **kwargs):
        self.request = (args, kwargs)
        return FakeResponse(self.payload)

    async def aclose(self):
        return None


def message(text="Hello Gemini"):
    return IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id="message-1",
        conversation_id="conversation-1",
        sender_id="sender-1",
        text=text,
        received_at="2026-01-01T00:00:00Z",
    )


@pytest.mark.asyncio
async def test_gemini_gateway_returns_generated_text():
    gateway = GeminiModelGateway(Settings(gemini_api_key="test-key"))
    client = FakeHttpClient({"candidates": [{"content": {"parts": [{"text": "Hello back"}]}}]})
    gateway.http_client = client

    assert await gateway.generate_response(message()) == "Hello back"
    assert client.request[1]["params"]["key"] == "test-key"
    await gateway.aclose()


@pytest.mark.asyncio
async def test_gemini_gateway_rejects_empty_response():
    gateway = GeminiModelGateway(Settings(gemini_api_key="test-key"))
    gateway.http_client = FakeHttpClient({"candidates": [{"content": {"parts": [{}]}}]})

    with pytest.raises(ModelGatewayError):
        await gateway.generate_response(message())
    await gateway.aclose()


def test_gemini_gateway_requires_key():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiModelGateway(Settings())
