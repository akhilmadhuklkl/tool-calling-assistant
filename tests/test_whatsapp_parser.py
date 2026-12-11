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


def test_whatsapp_messages_with_missing_required_fields_are_ignored():
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "id": "missing-text",
                                    "from": "user-1",
                                    "timestamp": "1733904000",
                                    "type": "text",
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }

    assert parse_whatsapp_messages(payload) == []


def test_whatsapp_parser_handles_multiple_text_messages():
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "metadata": {"phone_number_id": "phone-1"},
                            "messages": [
                                {
                                    "id": "message-1",
                                    "from": "user-1",
                                    "timestamp": "1733904000",
                                    "type": "text",
                                    "text": {"body": "One"},
                                },
                                {
                                    "id": "message-2",
                                    "from": "user-1",
                                    "timestamp": "1733904001",
                                    "type": "text",
                                    "text": {"body": "Two"},
                                },
                            ],
                        }
                    }
                ]
            }
        ]
    }

    assert [message.text for message in parse_whatsapp_messages(payload)] == ["One", "Two"]
