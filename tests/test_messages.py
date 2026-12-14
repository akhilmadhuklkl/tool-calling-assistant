from datetime import UTC, datetime

import pytest
from app.models.messages import IncomingMessage, Platform
from pydantic import ValidationError


@pytest.mark.parametrize("field", ["external_message_id", "conversation_id", "sender_id"])
def test_incoming_message_rejects_blank_text_fields(field):
    values = {
        "platform": Platform.WHATSAPP,
        "external_message_id": "message-1",
        "conversation_id": "conversation-1",
        "sender_id": "sender-1",
        "text": "Hello",
        "received_at": datetime.now(UTC),
    }
    values[field] = "   "

    with pytest.raises(ValidationError):
        IncomingMessage(**values)


def test_incoming_message_rejects_blank_raw_event_id():
    with pytest.raises(ValidationError):
        IncomingMessage(
            platform=Platform.WHATSAPP,
            external_message_id="message-1",
            conversation_id="conversation-1",
            sender_id="sender-1",
            text="Hello",
            received_at=datetime.now(UTC),
            raw_event_id=" ",
        )


def test_incoming_message_rejects_oversized_identifiers():
    with pytest.raises(ValidationError):
        IncomingMessage(
            platform=Platform.WHATSAPP,
            external_message_id="x" * 513,
            conversation_id="conversation-1",
            sender_id="sender-1",
            text="Hello",
            received_at=datetime.now(UTC),
        )
