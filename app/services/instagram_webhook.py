"""Application service for processing Instagram webhook payloads."""

from typing import Protocol
import time

from app.channels.instagram_parser import parse_instagram_messages
from app.core.deduplication import InMemoryEventDeduplicator
from app.core.rate_limit import InMemoryRateLimiter
from app.core.authorization import AllowlistAuthorization
from app.core.channel_security import allowed_users_for, rate_limit_for
from app.core.config import Settings, get_settings
from app.models.messages import Platform
from app.models.identity import UserIdentity
from app.models.messages import IncomingMessage
from app.models.responses import OutgoingResponse
from app.core.logging_config import get_logger


class MessageBackend(Protocol):
    async def handle_message(self, message: IncomingMessage) -> OutgoingResponse:
        """Process a normalized incoming message."""


class ResponseSender(Protocol):
    async def send_text(self, response: OutgoingResponse) -> dict:
        """Send a normalized response to Instagram."""


class InstagramWebhookService:
    """Coordinate Instagram event parsing, protection, processing, and replies."""

    def __init__(
        self,
        backend: MessageBackend,
        sender: ResponseSender,
        deduplicator: InMemoryEventDeduplicator | None = None,
        rate_limiter: InMemoryRateLimiter | None = None,
        authorization: AllowlistAuthorization | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.backend = backend
        self.sender = sender
        configured_settings = settings or get_settings()
        self.deduplicator = deduplicator or InMemoryEventDeduplicator()
        limit, window = rate_limit_for(configured_settings, Platform.INSTAGRAM)
        self.rate_limiter = rate_limiter or InMemoryRateLimiter(limit, window)
        self.authorization = authorization or AllowlistAuthorization(
            allowed_users_for(configured_settings, Platform.INSTAGRAM)
        )
        self.logger = get_logger(__name__)

    async def process(self, payload: dict) -> dict[str, int]:
        """Process eligible text messages and return processing counts."""

        started_at = time.perf_counter()
        counts = {
            "received": 0,
            "processed": 0,
            "duplicates": 0,
            "rate_limited": 0,
            "unauthorized": 0,
        }
        for message in parse_instagram_messages(payload):
            counts["received"] += 1
            user = UserIdentity(
                platform=message.platform,
                external_user_id=message.sender_id,
            )
            if not self.authorization.is_allowed(user):
                self.logger.warning("instagram_user_unauthorized", sender_id=message.sender_id)
                counts["unauthorized"] += 1
                continue
            if self.deduplicator.is_duplicate(message):
                self.logger.info("instagram_message_duplicate", message_id=message.external_message_id)
                counts["duplicates"] += 1
                continue
            if not self.rate_limiter.allow(f"instagram:{message.sender_id}"):
                self.logger.warning("instagram_user_rate_limited", sender_id=message.sender_id)
                counts["rate_limited"] += 1
                continue

            response = await self.backend.handle_message(message)
            await self.sender.send_text(response)
            counts["processed"] += 1
        self.logger.info(
            "instagram_webhook_processed",
            **counts,
            duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
        )
        return counts
