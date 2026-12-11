"""Bounded in-memory conversation history for the MVP."""

from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone

from app.models.messages import IncomingMessage
from app.models.responses import OutgoingResponse


@dataclass(frozen=True)
class ConversationTurn:
    """A normalized conversation event stored for model context."""

    role: str
    text: str
    created_at: datetime


class InMemoryConversationHistory:
    """Store only the most recent turns for each conversation."""

    def __init__(self, max_turns: int = 20) -> None:
        if max_turns < 1:
            raise ValueError("max_turns must be at least 1")
        self.max_turns = max_turns
        self._history: dict[str, deque[ConversationTurn]] = defaultdict(
            lambda: deque(maxlen=self.max_turns)
        )

    def add_incoming(self, message: IncomingMessage) -> None:
        self._history[message.conversation_id].append(
            ConversationTurn(
                role="user",
                text=message.text,
                created_at=message.received_at,
            )
        )

    def add_outgoing(self, response: OutgoingResponse) -> None:
        self._history[response.conversation_id].append(
            ConversationTurn(
                role="assistant",
                text=response.text,
                created_at=datetime.now(timezone.utc),
            )
        )

    def get(self, conversation_id: str) -> tuple[ConversationTurn, ...]:
        """Return turns in chronological order."""

        return tuple(self._history.get(conversation_id, ()))

    def clear(self, conversation_id: str) -> None:
        self._history.pop(conversation_id, None)
