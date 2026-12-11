"""Duplicate webhook-event protection for local development."""

import time

from app.models.messages import IncomingMessage


class InMemoryEventDeduplicator:
    """Remember processed message IDs for a bounded amount of time."""

    def __init__(self, ttl_seconds: float = 86_400.0) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be greater than 0")
        self.ttl_seconds = ttl_seconds
        self._seen: dict[str, float] = {}

    @staticmethod
    def event_key(message: IncomingMessage) -> str:
        """Build a platform-scoped event key."""

        return f"{message.platform.value}:{message.external_message_id}"

    def is_duplicate(self, message: IncomingMessage, now: float | None = None) -> bool:
        """Return whether an event was already recorded in the TTL window."""

        current_time = time.monotonic() if now is None else now
        self._remove_expired(current_time)
        key = self.event_key(message)
        if key in self._seen:
            return True
        self._seen[key] = current_time
        return False

    def _remove_expired(self, now: float) -> None:
        cutoff = now - self.ttl_seconds
        expired = [key for key, timestamp in self._seen.items() if timestamp <= cutoff]
        for key in expired:
            del self._seen[key]
