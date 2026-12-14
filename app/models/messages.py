"""Normalized message models shared by all channel adapters."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class Platform(StrEnum):
    """Supported message sources."""

    WHATSAPP = "whatsapp"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"


class MessageType(StrEnum):
    """Message types supported by the MVP."""

    TEXT = "text"


class IncomingMessage(BaseModel):
    """Platform-independent representation of an incoming user message."""

    platform: Platform
    external_message_id: str = Field(min_length=1, max_length=512)
    conversation_id: str = Field(min_length=1, max_length=512)
    sender_id: str = Field(min_length=1, max_length=512)
    text: str = Field(min_length=1, max_length=10_000)
    message_type: MessageType = MessageType.TEXT
    received_at: datetime
    raw_event_id: str | None = Field(default=None, max_length=512)

    @field_validator("external_message_id", "conversation_id", "sender_id", "raw_event_id")
    @classmethod
    def reject_blank_values(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Value cannot be blank")
        return value

