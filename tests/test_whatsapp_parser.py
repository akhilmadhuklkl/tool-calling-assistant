"""Tests for WhatsApp payload parsing."""

import json
from datetime import datetime, timezone
from pathlib import Path

from app.channels.whatsapp_parser import parse_whatsapp_messages
from app.models.messages import Platform


def test_parse_whatsapp_text_message():
    payload = json.loads(
        (Path(__file__).parent / "fixtures" / "whatsapp_text_message.json").read_text(
            encoding="utf-8"
        )
    )

    messages = parse_whatsapp_messages(payload)

    assert len(messages) == 1
    assert messages[0].platform == Platform.WHATSAPP
    assert messages[0].external_message_id == "wamid-example-1"
    assert messages[0].conversation_id == "phone-1:919999999999"
    assert messages[0].text == "Hello assistant"
    assert messages[0].received_at == datetime.fromtimestamp(1733904000, timezone.utc)


def test_non_text_status_events_are_ignored():
    payload = {
        "entry": [{"changes": [{"value": {"statuses": [{"id": "wamid-1"}]}}]}]
    }

    assert parse_whatsapp_messages(payload) == []
