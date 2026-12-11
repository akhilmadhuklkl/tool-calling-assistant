"""Translate Instagram Messaging webhook payloads into normalized messages."""

from datetime import datetime, timezone
from typing import Any

from app.models.messages import IncomingMessage, Platform


def parse_instagram_messages(payload: dict[str, Any]) -> list[IncomingMessage]:
    """Extract text Direct Messages from an Instagram webhook payload."""

    parsed_messages: list[IncomingMessage] = []
    for entry in payload.get("entry", []):
        entry_id = entry.get("id", "unknown-account")
        events = list(entry.get("messaging", []))
        for change in entry.get("changes", []):
            events.extend(change.get("value", {}).get("messaging", []))

        for event in events:
            raw_message = event.get("message", {})
            message_id = raw_message.get("mid") or raw_message.get("id")
            sender_id = event.get("sender", {}).get("id")
            text = raw_message.get("text")
            timestamp = event.get("timestamp")
            if not all((message_id, sender_id, text, timestamp)):
                continue

            parsed_messages.append(
                IncomingMessage(
                    platform=Platform.INSTAGRAM,
                    external_message_id=message_id,
                    conversation_id=f"{entry_id}:{sender_id}",
                    sender_id=sender_id,
                    text=text,
                    received_at=datetime.fromtimestamp(
                        int(timestamp) / 1000,
                        tz=timezone.utc,
                    ),
                    raw_event_id=entry_id,
                )
            )
    return parsed_messages
