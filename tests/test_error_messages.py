"""Tests for platform-specific user-facing errors."""

import pytest

from app.channels.error_messages import format_tool_error
from app.models.messages import Platform


@pytest.mark.parametrize("platform", list(Platform))
def test_error_message_is_available_for_each_platform(platform):
    message = format_tool_error(platform, "tool_timeout", "internal detail")

    assert platform.value in message.lower()
    assert "too long" in message
    assert "internal detail" not in message


def test_unknown_error_type_has_safe_fallback():
    message = format_tool_error(Platform.WHATSAPP, "unexpected", "secret detail")

    assert message == "WhatsApp assistant: I could not complete that request."
