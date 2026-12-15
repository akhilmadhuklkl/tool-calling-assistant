"""Tests for assistant and conversation-history integration."""

import asyncio
from datetime import UTC, datetime

from app.models.messages import IncomingMessage, Platform
from app.services.assistant import AssistantBackend, InMemoryConversationStore
from app.services.conversation_history import InMemoryConversationHistory
from app.services.model_gateway import ModelGatewayError
from app.services.tool_selection import ModelDecision, ToolCallRequest


class RecordingGateway:
    def __init__(self):
        self.histories = []

    async def generate_response(self, message, history=()):
        self.histories.append(tuple(history))
        return "Assistant response"


class FailingGateway:
    async def generate_response(self, message, history=()):
        raise ModelGatewayError("provider unavailable")


class OneToolSelector:
    def __init__(self):
        self.used = False

    async def select(self, message, history=None):
        if not self.used:
            self.used = True
            return ModelDecision(
                tool_call=ToolCallRequest(
                    name="document_search", arguments={"query": "Gemini"}, call_id="call-1"
                )
            )
        return ModelDecision(text="Tool result summarized")


class NoopToolExecutor:
    async def execute(self, name, arguments):
        return {"ok": True}


class FailingSelector:
    async def select(self, message, history=None):
        raise ModelGatewayError("provider selection failed")


def store_message(text: str) -> IncomingMessage:
    return IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id=f"store-{text}",
        conversation_id="conversation-3",
        sender_id="sender-3",
        text=text,
        received_at=datetime.now(UTC),
    )


def test_assistant_records_incoming_and_outgoing_turns():
    gateway = RecordingGateway()
    history = InMemoryConversationHistory()
    backend = AssistantBackend(gateway, conversation_history=history)
    message = IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id="message-1",
        conversation_id="conversation-1",
        sender_id="sender-1",
        text="Hello",
        received_at=datetime.now(UTC),
    )

    response = asyncio.run(backend.handle_message(message))

    assert response.text == "Assistant response"
    assert [(turn.role, turn.text) for turn in history.get("conversation-1")] == [
        ("user", "Hello"),
        ("assistant", "Assistant response"),
    ]
    assert len(gateway.histories) == 1


def test_assistant_returns_safe_fallback_when_model_provider_fails():
    backend = AssistantBackend(FailingGateway())
    message = IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id="message-2",
        conversation_id="conversation-2",
        sender_id="sender-2",
        text="Hello",
        received_at=datetime.now(UTC),
    )

    response = asyncio.run(backend.handle_message(message))

    assert "temporarily unable" in response.text


def test_assistant_exposes_tool_activity_metadata():
    backend = AssistantBackend(
        RecordingGateway(), selector=OneToolSelector(), executor=NoopToolExecutor()
    )

    response = asyncio.run(backend.handle_message(store_message("Search docs")))

    assert response.text == "Tool result summarized"
    assert response.metadata == {"tools_called": "document_search"}


def test_assistant_returns_safe_fallback_when_tool_selection_fails():
    backend = AssistantBackend(
        RecordingGateway(), selector=FailingSelector(), executor=NoopToolExecutor()
    )

    response = asyncio.run(backend.handle_message(store_message("Search docs")))

    assert "temporarily unable" in response.text


def test_default_conversation_store_rejects_invalid_limits():
    import pytest

    with pytest.raises(ValueError):
        InMemoryConversationStore(max_turns=0)
    with pytest.raises(ValueError):
        InMemoryConversationStore(max_chars=0)


def test_default_conversation_store_is_bounded():
    import asyncio

    store = InMemoryConversationStore(max_turns=2, max_chars=20)
    asyncio.run(store.append(store_message("first")))
    asyncio.run(store.append(store_message("second")))
    asyncio.run(store.append(store_message("third")))

    messages = asyncio.run(store.history_for("conversation-3"))

    assert [message.text for message in messages] == ["second", "third"]


def test_assistant_closes_gateway_resources():
    import asyncio

    class ClosableGateway:
        def __init__(self):
            self.closed = False

        async def aclose(self):
            self.closed = True

    gateway = ClosableGateway()
    backend = AssistantBackend(gateway)

    asyncio.run(backend.aclose())

    assert gateway.closed


def test_assistant_context_manager_closes_gateway_resources():
    import asyncio

    class ClosableGateway:
        def __init__(self):
            self.closed = False

        async def aclose(self):
            self.closed = True

    gateway = ClosableGateway()

    async def run():
        async with AssistantBackend(gateway):
            pass

    asyncio.run(run())

    assert gateway.closed
