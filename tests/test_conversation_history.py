"""Tests for bounded conversation history."""

from datetime import UTC, datetime

import pytest
from app.models.messages import IncomingMessage, Platform
from app.models.responses import OutgoingResponse
from app.services.conversation_history import InMemoryConversationHistory


def incoming(conversation_id: str, text: str) -> IncomingMessage:
    return IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id=f"id-{text}",
        conversation_id=conversation_id,
        sender_id="user-1",
        text=text,
        received_at=datetime.now(UTC),
    )


def test_history_stores_incoming_and_outgoing_turns():
    history = InMemoryConversationHistory()
    history.add_incoming(incoming("conversation-1", "Hello"))
    history.add_outgoing(
        OutgoingResponse(
            platform=Platform.WHATSAPP,
            conversation_id="conversation-1",
            recipient_id="user-1",
            text="Hi there",
        )
    )

    turns = history.get("conversation-1")

    assert [(turn.role, turn.text) for turn in turns] == [
        ("user", "Hello"),
        ("assistant", "Hi there"),
    ]


def test_history_isolated_by_conversation():
    history = InMemoryConversationHistory()
    history.add_incoming(incoming("conversation-1", "One"))
    history.add_incoming(incoming("conversation-2", "Two"))

    assert [turn.text for turn in history.get("conversation-1")] == ["One"]
    assert [turn.text for turn in history.get("conversation-2")] == ["Two"]


def test_history_is_bounded():
    history = InMemoryConversationHistory(max_turns=2)
    history.add_incoming(incoming("conversation-1", "One"))
    history.add_incoming(incoming("conversation-1", "Two"))
    history.add_incoming(incoming("conversation-1", "Three"))

    assert [turn.text for turn in history.get("conversation-1")] == ["Two", "Three"]


def test_history_rejects_invalid_limit():
    with pytest.raises(ValueError):
        InMemoryConversationHistory(max_turns=0)


def test_history_rejects_invalid_character_limit():
    with pytest.raises(ValueError):
        InMemoryConversationHistory(max_chars=0)


def test_history_is_bounded_by_character_limit():
    history = InMemoryConversationHistory(max_turns=10, max_chars=6)
    history.add_incoming(incoming("conversation-1", "1234"))
    history.add_incoming(incoming("conversation-1", "5678"))

    assert [turn.text for turn in history.get("conversation-1")] == ["5678"]
