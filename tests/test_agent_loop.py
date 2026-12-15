"""Tests for bounded agent execution."""

from datetime import UTC, datetime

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
    received_at=datetime.now(UTC),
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


class TwoStepSelector:
    def __init__(self):
        self.calls = 0

    async def select(self, message, history=None):
        self.calls += 1
        if self.calls < 3:
            return ModelDecision(
                tool_call=ToolCallRequest(
                    name="document_search",
                    arguments={"query": "project"},
                    call_id=f"call-{self.calls}",
                )
            )
        return ModelDecision(text="Done")


@pytest.mark.asyncio
async def test_agent_loop_stops_at_five_steps():
    loop = AgentLoop(
        selector=AlwaysToolSelector(),
        executor=SuccessfulExecutor(),
        settings=Settings(max_agent_steps=5),
    )

    with pytest.raises(MaxAgentStepsExceeded, match="maximum of 5 steps"):
        await loop.run(MESSAGE)


@pytest.mark.asyncio
async def test_agent_loop_tracks_tools_in_execution_order():
    loop = AgentLoop(
        selector=TwoStepSelector(),
        executor=SuccessfulExecutor(),
        settings=Settings(max_agent_steps=5),
    )

    assert await loop.run(MESSAGE) == "Done"
    assert loop.last_tool_calls == ["document_search", "document_search"]


def test_max_agent_steps_cannot_exceed_five():
    with pytest.raises(ValueError):
        Settings(max_agent_steps=6)
