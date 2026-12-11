"""Tests for bounded agent execution."""

from datetime import datetime, timezone

import pytest

from app.core.config import Settings
from app.models.messages import IncomingMessage, Platform
from app.services.agent_loop import AgentLoop, MaxAgentStepsExceeded
from app.services.tool_selection import ModelDecision, ToolCallRequest


MESSAGE = IncomingMessage(
    platform=Platform.WHATSAPP,
    external_message_id="message-1",
    conversation_id="conversation-1",
    sender_id="sender-1",
    text="Search the project",
    received_at=datetime.now(timezone.utc),
)


class AlwaysToolSelector:
    async def select(self, message, history=None):
        return ModelDecision(
            tool_call=ToolCallRequest(
                name="document_search",
                arguments={"query": "project"},
                call_id="call-1",
            )
        )


class SuccessfulExecutor:
    async def execute(self, name, arguments):
        return {"matches": ["project result"]}


@pytest.mark.asyncio
async def test_agent_loop_stops_at_five_steps():
    loop = AgentLoop(
        selector=AlwaysToolSelector(),
        executor=SuccessfulExecutor(),
        settings=Settings(max_agent_steps=5),
    )

    with pytest.raises(MaxAgentStepsExceeded, match="maximum of 5 steps"):
        await loop.run(MESSAGE)


def test_max_agent_steps_cannot_exceed_five():
    with pytest.raises(ValueError):
        Settings(max_agent_steps=6)
