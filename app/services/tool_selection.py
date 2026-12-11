"""Model-driven selection between a direct response and a tool call."""

import json
from dataclasses import dataclass
from typing import Any

from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.core.prompts import ASSISTANT_SYSTEM_PROMPT
from app.models.messages import IncomingMessage
from app.tools.definitions import tool_definitions


@dataclass(frozen=True)
class ToolCallRequest:
    """A tool call requested by the model."""

    name: str
    arguments: dict[str, Any]
    call_id: str


@dataclass(frozen=True)
class ModelDecision:
    """Either a final text response or a tool call request."""

    text: str | None = None
    tool_call: ToolCallRequest | None = None

    @property
    def needs_tool(self) -> bool:
        return self.tool_call is not None


class OpenAIToolSelector:
    """Use OpenAI tool calling to select the next assistant action."""

    def __init__(
        self,
        settings: Settings | None = None,
        system_prompt: str = ASSISTANT_SYSTEM_PROMPT,
    ) -> None:
        self.settings = settings or get_settings()
        if self.settings.openai_api_key is None:
            raise ValueError("OPENAI_API_KEY is required for tool selection")
        self.client = AsyncOpenAI(api_key=self.settings.openai_api_key.get_secret_value())
        self.system_prompt = system_prompt

    async def select(
        self,
        message: IncomingMessage,
        history: list[dict[str, Any]] | None = None,
    ) -> ModelDecision:
        """Ask the model to answer directly or select one available tool."""

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.system_prompt},
            *(history or []),
            {"role": "user", "content": message.text},
        ]
        completion = await self.client.chat.completions.create(
            model=self.settings.openai_model,
            messages=messages,
            tools=tool_definitions(),
            tool_choice="auto",
        )
        assistant_message = completion.choices[0].message
        tool_calls = assistant_message.tool_calls or []

        if tool_calls:
            selected_call = tool_calls[0]
            return ModelDecision(
                tool_call=ToolCallRequest(
                    name=selected_call.function.name,
                    arguments=json.loads(selected_call.function.arguments),
                    call_id=selected_call.id,
                )
            )

        if not assistant_message.content:
            raise RuntimeError("The model returned neither a response nor a tool call")
        return ModelDecision(text=assistant_message.content)
