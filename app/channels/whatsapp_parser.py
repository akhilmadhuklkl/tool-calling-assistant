"""Translate WhatsApp webhook payloads into normalized messages."""

from datetime import datetime, timezone
from typing import Any

from app.models.messages import IncomingMessage, Platform


def parse_whatsapp_messages(payload: dict[str, Any]) -> list[IncomingMessage]:
    """Extract text messages from a WhatsApp webhook payload."""

    parsed_messages: list[IncomingMessage] = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            metadata = value.get("metadata", {})
            phone_number_id = metadata.get("phone_number_id", "unknown-phone")
            for raw_message in value.get("messages", []):
                if raw_message.get("type") != "text":
                    continue

                message_id = raw_message.get("id")
                sender_id = raw_message.get("from")
                text = raw_message.get("text", {}).get("body")
                timestamp = raw_message.get("timestamp")
                if not all((message_id, sender_id, text, timestamp)):
                    continue

                parsed_messages.append(
                    IncomingMessage(
                        platform=Platform.WHATSAPP,
                        external_message_id=message_id,
                        conversation_id=f"{phone_number_id}:{sender_id}",
                        sender_id=sender_id,
                        text=text,
                        received_at=datetime.fromtimestamp(int(timestamp), tz=timezone.utc),
                        raw_event_id=entry.get("id"),
                    )
                )
    return parsed_messages
