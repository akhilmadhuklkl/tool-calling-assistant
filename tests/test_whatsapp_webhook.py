"""Tests for the WhatsApp processing pipeline."""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import Settings
from app.main import app
from app.models.messages import IncomingMessage, Platform
from app.models.responses import OutgoingResponse
from app.services.whatsapp_webhook import WhatsAppWebhookService


client = TestClient(app)


@pytest.mark.asyncio
async def test_whatsapp_pipeline_processes_message_once():
    class Backend:
        async def handle_message(self, message: IncomingMessage):
            return OutgoingResponse(
                platform=message.platform,
                conversation_id=message.conversation_id,
                recipient_id=message.sender_id,
                text="Processed",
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
                "id": "business-1",
                "changes": [
                    {
                        "value": {
                            "metadata": {"phone_number_id": "phone-1"},
                            "messages": [
                                {
                                    "id": "wamid-1",
                                    "from": "user-1",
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
    sender = Sender()
    service = WhatsAppWebhookService(Backend(), sender)

    first = await service.process(payload)
    second = await service.process(payload)

    assert first == {"received": 1, "processed": 1, "duplicates": 0, "rate_limited": 0, "unauthorized": 0}
    assert second == {"received": 1, "processed": 0, "duplicates": 1, "rate_limited": 0, "unauthorized": 0}
    assert len(sender.responses) == 1
