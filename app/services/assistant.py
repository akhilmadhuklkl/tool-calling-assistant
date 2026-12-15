"""Central assistant backend independent of social-platform details."""

from collections.abc import Sequence
from typing import Protocol

from app.core.config import Settings, get_settings
from app.core.logging_config import get_logger
from app.models.messages import IncomingMessage
from app.models.responses import OutgoingResponse
from app.services.agent_loop import AgentLoop, ToolExecutor, ToolSelector
from app.services.conversation_history import InMemoryConversationHistory
from app.services.model_gateway import ModelGatewayError


class ModelGateway(Protocol):
    """Interface implemented by the AI model integration."""

    async def generate_response(
        self,
        message: IncomingMessage,
        history: Sequence[object] = (),
    ) -> str:
        """Generate a response for a normalized incoming message."""


class ConversationStore(Protocol):
    """Interface for loading conversation history."""

    async def history_for(self, conversation_id: str) -> Sequence[IncomingMessage]:
        """Return recent messages for a conversation."""


class InMemoryConversationStore:
    """Small local store for development and tests."""

    def __init__(self, max_turns: int = 20, max_chars: int = 40_000) -> None:
        if max_turns < 1:
            raise ValueError("max_turns must be at least 1")
        if max_chars < 1:
            raise ValueError("max_chars must be at least 1")
        self.max_turns = max_turns
        self.max_chars = max_chars
        self._messages: dict[str, list[IncomingMessage]] = {}

    async def history_for(self, conversation_id: str) -> Sequence[IncomingMessage]:
        return tuple(self._messages.get(conversation_id, ()))

    async def append(self, message: IncomingMessage) -> None:
        messages = self._messages.setdefault(message.conversation_id, [])
        messages.append(message)
        while len(messages) > 1 and (
            len(messages) > self.max_turns
            or sum(len(item.text) for item in messages) > self.max_chars
        ):
            messages.pop(0)


class AssistantBackend:
    """Coordinates message history, AI generation, and response construction."""

    def __init__(
        self,
        model_gateway: ModelGateway,
        conversation_store: ConversationStore | None = None,
        conversation_history: InMemoryConversationHistory | None = None,
        settings: Settings | None = None,
        selector: ToolSelector | None = None,
        executor: ToolExecutor | None = None,
    ) -> None:
        self.model_gateway = model_gateway
        configured_settings = settings or get_settings()
        self.conversation_store = conversation_store or InMemoryConversationStore(
            max_turns=configured_settings.conversation_max_turns,
            max_chars=configured_settings.conversation_max_chars,
        )
        self.conversation_history = conversation_history
        self.logger = get_logger(__name__)
        self.agent_loop = AgentLoop(selector, executor, configured_settings) if selector and executor else None

    async def handle_message(self, message: IncomingMessage) -> OutgoingResponse:
        """Process one normalized message and build a normalized response."""

        history = (
            self.conversation_history.get(message.conversation_id)
            if self.conversation_history is not None
            else await self.conversation_store.history_for(message.conversation_id)
        )
        try:
            if self.agent_loop is not None:
                response_text = await self.agent_loop.run(message)
            else:
                response_text = await self.model_gateway.generate_response(message, history)
        except ModelGatewayError:
            self.logger.warning(
                "model_provider_failure",
                platform=message.platform,
                conversation_id=message.conversation_id,
            )
            response_text = (
                "I’m sorry, but I’m temporarily unable to generate a response. "
                "Please try again shortly."
            )
        if self.conversation_history is not None:
            self.conversation_history.add_incoming(message)

        if isinstance(self.conversation_store, InMemoryConversationStore):
            await self.conversation_store.append(message)

        response = OutgoingResponse(
            platform=message.platform,
            conversation_id=message.conversation_id,
            recipient_id=message.sender_id,
            text=response_text,
            reply_to_message_id=message.external_message_id,
            metadata=(
                {"tools_called": ",".join(self.agent_loop.last_tool_calls)}
                if self.agent_loop and self.agent_loop.last_tool_calls
                else {}
            ),
        )
        if self.conversation_history is not None:
            self.conversation_history.add_outgoing(response)
        return response

    async def aclose(self) -> None:
        """Close model resources when the configured gateway supports cleanup."""

        close = getattr(self.model_gateway, "aclose", None)
        if close is not None:
            await close()
        selector_close = getattr(self.agent_loop.selector, "aclose", None) if self.agent_loop else None
        if selector_close is not None and selector_close is not close:
            await selector_close()

    async def __aenter__(self) -> "AssistantBackend":
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        await self.aclose()
