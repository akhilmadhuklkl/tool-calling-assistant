"""Tests for Instagram Direct Message parsing."""

import json
from datetime import datetime, timezone
from pathlib import Path

from app.channels.instagram_parser import parse_instagram_messages
from app.models.messages import Platform


def test_parse_instagram_text_message():
    payload = json.loads(
        (Path(__file__).parent / "fixtures" / "instagram_text_message.json").read_text(
            encoding="utf-8"
        )
    )

    messages = parse_instagram_messages(payload)

    assert len(messages) == 1
    assert messages[0].platform == Platform.INSTAGRAM
    assert messages[0].external_message_id == "igmid-example-1"
    assert messages[0].conversation_id == "instagram-account-1:instagram-user-1"
    assert messages[0].text == "Hello assistant"
    assert messages[0].received_at == datetime.fromtimestamp(1733904000, timezone.utc)


def test_non_text_instagram_events_are_ignored():
    payload = {
        "entry": [
            {
                "id": "instagram-account-1",
                "messaging": [{"sender": {"id": "user-1"}, "reaction": {"action": "react"}}],
            }
        ]
    }

    assert parse_instagram_messages(payload) == []
