"""Central assistant backend independent of social-platform details."""

from collections.abc import Sequence
from typing import Protocol

from app.models.messages import IncomingMessage
from app.models.responses import OutgoingResponse


class ModelGateway(Protocol):
    """Interface implemented by the AI model integration."""

    async def generate_response(
        self,
        message: IncomingMessage,
        history: Sequence[IncomingMessage] = (),
    ) -> str:
        """Generate a response for a normalized incoming message."""


class ConversationStore(Protocol):
    """Interface for loading conversation history."""

    async def history_for(self, conversation_id: str) -> Sequence[IncomingMessage]:
        """Return recent messages for a conversation."""


class InMemoryConversationStore:
    """Small local store for development and tests."""

    def __init__(self) -> None:
        self._messages: dict[str, list[IncomingMessage]] = {}

    async def history_for(self, conversation_id: str) -> Sequence[IncomingMessage]:
        return tuple(self._messages.get(conversation_id, ()))

    async def append(self, message: IncomingMessage) -> None:
        self._messages.setdefault(message.conversation_id, []).append(message)


class AssistantBackend:
    """Coordinates message history, AI generation, and response construction."""

    def __init__(
        self,
        model_gateway: ModelGateway,
        conversation_store: ConversationStore | None = None,
    ) -> None:
        self.model_gateway = model_gateway
        self.conversation_store = conversation_store or InMemoryConversationStore()

    async def handle_message(self, message: IncomingMessage) -> OutgoingResponse:
        """Process one normalized message and build a normalized response."""

        history = await self.conversation_store.history_for(message.conversation_id)
        response_text = await self.model_gateway.generate_response(message, history)

        if isinstance(self.conversation_store, InMemoryConversationStore):
            await self.conversation_store.append(message)

        return OutgoingResponse(
            platform=message.platform,
            conversation_id=message.conversation_id,
            recipient_id=message.sender_id,
            text=response_text,
            reply_to_message_id=message.external_message_id,
        )
