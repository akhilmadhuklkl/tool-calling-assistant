"""Model-driven selection between a direct response and a tool call."""

import json
from dataclasses import dataclass
from typing import Any

import httpx
from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.core.prompts import ASSISTANT_SYSTEM_PROMPT
from app.models.messages import IncomingMessage
from app.services.model_gateway import ModelGatewayError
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


class GeminiToolSelector:
    """Use Gemini function calling to select the next assistant action."""

    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __init__(self, settings: Settings | None = None, system_prompt: str = ASSISTANT_SYSTEM_PROMPT) -> None:
        self.settings = settings or get_settings()
        if self.settings.gemini_api_key is None or not self.settings.gemini_api_key.get_secret_value().strip():
            raise ValueError("GEMINI_API_KEY is required for tool selection")
        self.system_prompt = system_prompt
        self.http_client = httpx.AsyncClient(timeout=self.settings.model_http_timeout_seconds)

    async def aclose(self) -> None:
        await self.http_client.aclose()

    async def select(self, message: IncomingMessage, history: list[dict[str, Any]] | None = None) -> ModelDecision:
        contents: list[dict[str, Any]] = []
        for item in history or []:
            if item.get("role") == "assistant" and item.get("tool_calls"):
                call = item["tool_calls"][0]
                function = call["function"]
                contents.append({
                    "role": "model",
                    "parts": [{"functionCall": {"name": function["name"], "args": json.loads(function["arguments"])}}],
                })
            elif item.get("role") == "tool":
                contents.append({
                    "role": "user",
                    "parts": [{"functionResponse": {"name": self._tool_name_for_response(history, item), "response": json.loads(item["content"])}}],
                })
            elif item.get("content"):
                contents.append({"role": "user", "parts": [{"text": item["content"]}]})
        contents.append({"role": "user", "parts": [{"text": message.text}]})
        declarations = []
        for definition in tool_definitions():
            function = definition["function"]
            declarations.append({"name": function["name"], "description": function["description"], "parameters": function["parameters"]})
        payload = {
            "systemInstruction": {"parts": [{"text": self.system_prompt}]},
            "contents": contents,
            "tools": [{"functionDeclarations": declarations}],
            "toolConfig": {"functionCallingConfig": {"mode": "AUTO"}},
        }
        try:
            response = await self.http_client.post(
                self.endpoint.format(model=self.settings.gemini_model),
                params={"key": self.settings.gemini_api_key.get_secret_value()},
                json=payload,
            )
            response.raise_for_status()
            candidate = response.json()["candidates"][0]["content"]["parts"][0]
        except Exception as exc:
            raise ModelGatewayError("The model provider could not select a tool") from exc
        if "functionCall" in candidate:
            call = candidate["functionCall"]
            return ModelDecision(tool_call=ToolCallRequest(name=call["name"], arguments=call.get("args", {}), call_id=call["name"]))
        text = candidate.get("text")
        if not text:
            raise ModelGatewayError("The model returned neither a response nor a tool call")
        return ModelDecision(text=text)

    @staticmethod
    def _tool_name_for_response(history: list[dict[str, Any]], item: dict[str, Any]) -> str:
        """Resolve a Gemini function-response name from the preceding model call."""
        call_id = item.get("tool_call_id")
        for previous in reversed(history):
            if previous.get("role") != "assistant":
                continue
            for call in previous.get("tool_calls", []):
                if call.get("id") == call_id:
                    return call["function"]["name"]
        return "unknown_tool"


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
