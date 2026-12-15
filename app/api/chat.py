"""Chat endpoint for the local Mission Control UI."""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, field_validator

from app.models.messages import IncomingMessage, Platform

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    """Text message submitted from the local UI."""

    message: str = Field(min_length=1, max_length=10_000)
    conversation_id: str = Field(default="local-console", min_length=1, max_length=512)

    @field_validator("message", "conversation_id")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value cannot be blank")
        return value


@router.post("/chat")
async def chat(request: ChatRequest, http_request: Request) -> dict[str, object]:
    """Generate a response for a local-console message."""

    backend = getattr(http_request.app.state, "assistant_backend", None)
    if backend is None:
        raise HTTPException(status_code=503, detail="Chat assistant is not configured")
    now = datetime.now(UTC)
    message = IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id=f"local-{now.timestamp()}",
        conversation_id=request.conversation_id,
        sender_id="local-console",
        text=request.message,
        received_at=now,
    )
    try:
        response = await backend.handle_message(message)
    except Exception as error:  # noqa: BLE001 - API boundary hides internal details
        raise HTTPException(status_code=503, detail="Chat assistant is temporarily unavailable") from error
    return {
        "conversation_id": response.conversation_id,
        "text": response.text,
        "platform": response.platform,
        "metadata": getattr(response, "metadata", {}),
    }
