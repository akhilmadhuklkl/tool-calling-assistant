"""Integration tests for channel authorization and rate limiting."""

import pytest

from app.core.authorization import AllowlistAuthorization
from app.core.rate_limit import InMemoryRateLimiter
from app.models.messages import IncomingMessage
from app.models.responses import OutgoingResponse
from app.services.instagram_webhook import InstagramWebhookService
from app.services.whatsapp_webhook import WhatsAppWebhookService


class RecordingBackend:
    def __init__(self):
        self.messages = []

    async def handle_message(self, message):
        self.messages.append(message)
        return OutgoingResponse(
            platform=message.platform,
            conversation_id=message.conversation_id,
            recipient_id=message.sender_id,
            text="Processed",
        )


class RecordingSender:
    def __init__(self):
        self.responses = []

    async def send_text(self, response):
        self.responses.append(response)
        return {"ok": True}


def whatsapp_payload(message_id: str):
    return {
        "entry": [
            {
                "id": "business-1",
                "changes": [
                    {
                        "value": {
                            "metadata": {"phone_number_id": "phone-1"},
                            "messages": [
                                {
                                    "id": message_id,
                                    "from": "blocked-user",
                                    "timestamp": "1733904000",
                                    "type": "text",
                                    "text": {"body": "Hello"},
                                }
                            ],
                        }
                    }
                ],
            }
        ]
    }


def instagram_payload(message_id: str):
    return {
        "entry": [
            {
                "id": "instagram-account-1",
                "messaging": [
                    {
                        "sender": {"id": "approved-user"},
                        "timestamp": 1733904000000,
                        "message": {"mid": message_id, "text": "Hello"},
                    }
                ],
            }
        ]
    }


@pytest.mark.asyncio
async def test_unauthorized_whatsapp_user_never_reaches_backend():
    backend = RecordingBackend()
    sender = RecordingSender()
    service = WhatsAppWebhookService(
        backend,
        sender,
        authorization=AllowlistAuthorization({"whatsapp:approved-user"}),
    )

    counts = await service.process(whatsapp_payload("message-1"))

    assert counts["unauthorized"] == 1
    assert counts["processed"] == 0
    assert backend.messages == []
    assert sender.responses == []


@pytest.mark.asyncio
async def test_instagram_rate_limit_blocks_second_message():
    backend = RecordingBackend()
    sender = RecordingSender()
    service = InstagramWebhookService(
        backend,
        sender,
        rate_limiter=InMemoryRateLimiter(max_requests=1, window_seconds=60),
    )

    first = await service.process(instagram_payload("message-1"))
    second = await service.process(instagram_payload("message-2"))

    assert first["processed"] == 1
    assert second["rate_limited"] == 1
    assert len(backend.messages) == 1
    assert len(sender.responses) == 1
