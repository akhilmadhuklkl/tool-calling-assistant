"""Keep the test suite independent from a developer's real credentials."""

from datetime import UTC, datetime

import pytest
from app.core.config import Settings, get_settings
from app.models.messages import IncomingMessage, Platform
from app.models.responses import OutgoingResponse

# Tests must exercise explicit fixtures and defaults, never the repository's
# untracked .env file. Individual tests can still provide credentials directly
# with Settings(gemini_api_key="test-key").
Settings.model_config["env_file"] = None
get_settings.cache_clear()


@pytest.fixture
def sample_incoming_message() -> IncomingMessage:
    return IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id="fixture-message-1",
        conversation_id="fixture-conversation-1",
        sender_id="fixture-user-1",
        text="Hello from the test fixture",
        received_at=datetime(2026, 1, 1, tzinfo=UTC),
    )


@pytest.fixture
def sample_outgoing_response() -> OutgoingResponse:
    return OutgoingResponse(
        platform=Platform.WHATSAPP,
        conversation_id="fixture-conversation-1",
        recipient_id="fixture-user-1",
        text="Hello from the assistant fixture",
    )
