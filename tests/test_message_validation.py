"""Tests for normalized channel-message validation."""

from datetime import datetime, timezone

from app.channels.message_validation import validate_channel_message
from app.models.messages import IncomingMessage, MessageType, Platform


def make_message(platform=Platform.WHATSAPP, message_type=MessageType.TEXT, text="Hello"):
    return IncomingMessage(
        platform=platform,
        external_message_id="message-1",
        conversation_id="conversation-1",
        sender_id="sender-1",
        text=text,
        message_type=message_type,
        received_at=datetime.now(timezone.utc),
    )


def test_matching_text_message_is_valid():
    valid, reason = validate_channel_message(make_message(), Platform.WHATSAPP)

    assert valid is True
    assert reason is None


def test_wrong_platform_is_rejected():
    valid, reason = validate_channel_message(make_message(), Platform.INSTAGRAM)

    assert valid is False
    assert "platform" in reason


def test_whitespace_only_message_is_rejected():
    valid, reason = validate_channel_message(make_message(text="   "), Platform.WHATSAPP)

    assert valid is False
    assert "empty" in reason
