"""Tests for shared pytest fixtures."""

from app.models.messages import IncomingMessage
from app.models.responses import OutgoingResponse


def test_common_message_fixture(sample_incoming_message):
    assert isinstance(sample_incoming_message, IncomingMessage)
    assert sample_incoming_message.conversation_id == "fixture-conversation-1"


def test_common_response_fixture(sample_outgoing_response):
    assert isinstance(sample_outgoing_response, OutgoingResponse)
    assert sample_outgoing_response.recipient_id == "fixture-user-1"
