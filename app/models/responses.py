"""Normalized response models shared by all channel adapters."""

from enum import StrEnum

from pydantic import BaseModel, Field

from app.models.messages import Platform


class ResponseType(StrEnum):
    """Response types supported by the MVP."""

    TEXT = "text"


class OutgoingResponse(BaseModel):
    """Platform-independent response produced by the assistant."""

    platform: Platform
    conversation_id: str = Field(min_length=1)
    recipient_id: str = Field(min_length=1)
    text: str = Field(min_length=1, max_length=10_000)
    response_type: ResponseType = ResponseType.TEXT
    reply_to_message_id: str | None = None
    metadata: dict[str, str] = Field(default_factory=dict)

