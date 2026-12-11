"""Shared pytest fixtures for assistant tests."""

from datetime import datetime, timezone

import pytest

from app.models.messages import IncomingMessage, Platform
from app.models.responses import OutgoingResponse


@pytest.fixture
def sample_incoming_message() -> IncomingMessage:
    """Return a standard normalized WhatsApp message."""

    return IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id="fixture-message-1",
        conversation_id="fixture-conversation-1",
        sender_id="fixture-user-1",
        text="Hello from the test fixture",
        received_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
    )


@pytest.fixture
def sample_outgoing_response() -> OutgoingResponse:
    """Return a standard normalized assistant response."""

    return OutgoingResponse(
        platform=Platform.WHATSAPP,
        conversation_id="fixture-conversation-1",
        recipient_id="fixture-user-1",
        text="Hello from the assistant fixture",
    )
