"""Validation rules for normalized channel messages."""

from app.models.messages import IncomingMessage, MessageType, Platform


def validate_channel_message(
    message: IncomingMessage,
    expected_platform: Platform,
) -> tuple[bool, str | None]:
    """Validate that a normalized message is supported by its channel."""

    if message.platform != expected_platform:
        return False, "Message platform does not match the channel adapter"
    if message.message_type != MessageType.TEXT:
        return False, "Only text messages are supported by the MVP"
    if not message.text.strip():
        return False, "Message text cannot be empty"
    return True, None
