"""Tests for the Instagram processing pipeline."""

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import app
from app.models.messages import IncomingMessage, Platform
from app.models.responses import OutgoingResponse
from app.services.instagram_webhook import InstagramWebhookService


client = TestClient(app)


@pytest.mark.asyncio
async def test_instagram_pipeline_processes_message_once():
    class Backend:
        async def handle_message(self, message: IncomingMessage):
            return OutgoingResponse(
                platform=message.platform,
                conversation_id=message.conversation_id,
                recipient_id=message.sender_id,
                text="Processed on Instagram",
            )

    class Sender:
        def __init__(self):
            self.responses = []

        async def send_text(self, response):
            self.responses.append(response)
            return {"ok": True}

    payload = {
        "entry": [
            {
                "id": "instagram-account-1",
                "messaging": [
                    {
                        "sender": {"id": "instagram-user-1"},
                        "timestamp": 1733904000000,
                        "message": {"mid": "igmid-1", "text": "Hello"},
                    }
                ],
            }
        ]
    }
    sender = Sender()
    service = InstagramWebhookService(Backend(), sender)

    first = await service.process(payload)
    second = await service.process(payload)

    assert first == {"received": 1, "processed": 1, "duplicates": 0, "rate_limited": 0, "unauthorized": 0}
    assert second == {"received": 1, "processed": 0, "duplicates": 1, "rate_limited": 0, "unauthorized": 0}
    assert len(sender.responses) == 1
