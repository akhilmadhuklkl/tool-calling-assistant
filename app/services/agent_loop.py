"""Bounded model/tool execution loop."""

import json
from collections.abc import Mapping
from typing import Any, Protocol

from app.core.config import Settings, get_settings
from app.models.messages import IncomingMessage
from app.services.tool_selection import ModelDecision


class ToolSelector(Protocol):
    """Interface for selecting a final response or the next tool call."""

    async def select(
        self,
        message: IncomingMessage,
        history: list[dict[str, Any]] | None = None,
    ) -> ModelDecision:
        """Select the next model action."""


class ToolExecutor(Protocol):
    """Interface for executing a validated tool request."""

    async def execute(self, name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        """Execute a tool and return a JSON-compatible result."""


class MaxAgentStepsExceeded(RuntimeError):
    """Raised when the model does not finish within the configured limit."""


class AgentLoop:
    """Coordinate bounded model decisions and tool executions."""

    def __init__(
        self,
        selector: ToolSelector,
        executor: ToolExecutor,
        settings: Settings | None = None,
    ) -> None:
        self.selector = selector
        self.executor = executor
        self.settings = settings or get_settings()
        self.last_tool_calls: list[str] = []

    async def run(self, message: IncomingMessage) -> str:
        """Run the model/tool loop until a final text response is produced."""

        history: list[dict[str, Any]] = []
        self.last_tool_calls = []
        for _step in range(self.settings.max_agent_steps):
            decision = await self.selector.select(message, history)
            if not decision.needs_tool:
                if not decision.text:
                    raise RuntimeError("The model returned an empty final response")
                return decision.text

            assert decision.tool_call is not None
            tool_call = decision.tool_call
            self.last_tool_calls.append(tool_call.name)
            result = await self.executor.execute(tool_call.name, tool_call.arguments)
            history.extend(
                [
                    {
                        "role": "assistant",
                        "tool_calls": [
                            {
                                "id": tool_call.call_id,
                                "type": "function",
                                "function": {
                                    "name": tool_call.name,
                                    "arguments": json.dumps(tool_call.arguments),
                                },
                            }
                        ],
                    },
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.call_id,
                        "content": json.dumps(dict(result)),
                    },
                ]
            )

        raise MaxAgentStepsExceeded(
            f"Agent exceeded the maximum of {self.settings.max_agent_steps} steps"
        )
