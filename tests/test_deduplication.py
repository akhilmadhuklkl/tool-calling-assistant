"""Tests for duplicate webhook-event protection."""

from datetime import datetime, timezone

import pytest

from app.core.deduplication import InMemoryEventDeduplicator
from app.models.messages import IncomingMessage, Platform


def message(platform=Platform.WHATSAPP, message_id="message-1"):
    return IncomingMessage(
        platform=platform,
        external_message_id=message_id,
        conversation_id="conversation-1",
        sender_id="sender-1",
        text="Hello",
        received_at=datetime.now(timezone.utc),
    )


def test_duplicate_message_is_detected():
    deduplicator = InMemoryEventDeduplicator()
    incoming = message()

    assert deduplicator.is_duplicate(incoming, now=100) is False
    assert deduplicator.is_duplicate(incoming, now=101) is True


def test_same_external_id_on_different_platforms_is_not_duplicate():
    deduplicator = InMemoryEventDeduplicator()

    assert deduplicator.is_duplicate(message(Platform.WHATSAPP, "same"), now=100) is False
    assert deduplicator.is_duplicate(message(Platform.INSTAGRAM, "same"), now=100) is False


def test_event_is_available_again_after_ttl():
    deduplicator = InMemoryEventDeduplicator(ttl_seconds=60)
    incoming = message()

    assert deduplicator.is_duplicate(incoming, now=100) is False
    assert deduplicator.is_duplicate(incoming, now=161) is False


def test_deduplicator_rejects_invalid_ttl():
    with pytest.raises(ValueError):
        InMemoryEventDeduplicator(ttl_seconds=0)
