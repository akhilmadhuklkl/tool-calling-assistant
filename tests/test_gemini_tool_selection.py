from datetime import UTC, datetime

import pytest
from app.core.config import Settings
from app.models.messages import IncomingMessage, Platform
from app.services.tool_selection import GeminiToolSelector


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


def incoming(text="Check the project status"):
    return IncomingMessage(
        platform=Platform.WHATSAPP,
        conversation_id="conversation-1",
        sender_id="user-1",
        external_message_id="message-1",
        text=text,
        received_at=datetime.now(UTC),
    )


@pytest.mark.asyncio
async def test_gemini_selector_parses_function_call():
    selector = GeminiToolSelector(Settings(gemini_api_key="test-key"))
    client = FakeHttpClient({"candidates": [{"content": {"parts": [{"functionCall": {"name": "github_project", "args": {"action": "repository_status"}}}]}}]})
    selector.http_client = client

    decision = await selector.select(incoming())

    assert decision.needs_tool is True
    assert decision.tool_call.name == "github_project"
    assert decision.tool_call.arguments == {"action": "repository_status"}
    assert client.request[1]["json"]["tools"][0]["functionDeclarations"]
    await selector.aclose()


@pytest.mark.asyncio
async def test_gemini_selector_converts_tool_result_history():
    selector = GeminiToolSelector(Settings(gemini_api_key="test-key"))
    client = FakeHttpClient({"candidates": [{"content": {"parts": [{"text": "The repository is healthy."}]}}]})
    selector.http_client = client
    history = [
        {"role": "assistant", "tool_calls": [{"id": "github_project", "function": {"name": "github_project", "arguments": '{"action":"repository_status"}'}}]},
        {"role": "tool", "tool_call_id": "github_project", "content": '{"ok":true,"result":{"open_issues":0}}'},
    ]

    decision = await selector.select(incoming("Summarize that"), history)

    assert decision.text == "The repository is healthy."
    contents = client.request[1]["json"]["contents"]
    assert contents[0]["role"] == "model"
    assert contents[1]["parts"][0]["functionResponse"]["name"] == "github_project"
    await selector.aclose()


def test_gemini_selector_requires_key():
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        GeminiToolSelector(Settings())
