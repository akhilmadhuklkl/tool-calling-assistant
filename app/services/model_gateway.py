"""OpenAI-backed model gateway for the assistant backend."""

from collections.abc import Sequence

import httpx
from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.core.cost_tracking import CostTracker, UsageRecord
from app.core.prompts import ASSISTANT_SYSTEM_PROMPT
from app.models.messages import IncomingMessage


class GeminiModelGateway:
    """Generate assistant responses through Google's Gemini generateContent API."""

    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __init__(self, settings: Settings | None = None, system_prompt: str = ASSISTANT_SYSTEM_PROMPT, cost_tracker: CostTracker | None = None) -> None:
        self.settings = settings or get_settings()
        if self.settings.gemini_api_key is None or not self.settings.gemini_api_key.get_secret_value().strip():
            raise ValueError("GEMINI_API_KEY is required to use GeminiModelGateway")
        self.system_prompt = system_prompt
        self.cost_tracker = cost_tracker
        self.http_client = httpx.AsyncClient(timeout=self.settings.model_http_timeout_seconds)

    async def aclose(self) -> None:
        await self.http_client.aclose()

    async def __aenter__(self) -> "GeminiModelGateway":
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        await self.aclose()

    async def generate_response(self, message: IncomingMessage, history: Sequence[object] = ()) -> str:
        contents = []
        for previous in history:
            contents.append({"role": "model" if getattr(previous, "role", "user") == "assistant" else "user", "parts": [{"text": previous.text}]})
        contents.append({"role": "user", "parts": [{"text": message.text}]})
        payload = {"systemInstruction": {"parts": [{"text": self.system_prompt}]}, "contents": contents}
        try:
            response = await self.http_client.post(
                self.endpoint.format(model=self.settings.gemini_model),
                params={"key": self.settings.gemini_api_key.get_secret_value()},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as exc:
            raise ModelGatewayError("The model provider could not generate a response") from exc
        if not text:
            raise ModelGatewayError("The model provider returned an empty response")
        if len(text) > self.settings.model_max_response_chars:
            raise ModelGatewayError("The model provider returned an oversized response")
        return text


class OllamaModelGateway:
    """Generate responses from a local Ollama server."""

    def __init__(self, settings: Settings | None = None, system_prompt: str = ASSISTANT_SYSTEM_PROMPT) -> None:
        self.settings = settings or get_settings()
        self.system_prompt = system_prompt
        self.http_client = httpx.AsyncClient(timeout=self.settings.model_http_timeout_seconds)

    async def aclose(self) -> None:
        await self.http_client.aclose()

    async def generate_response(self, message: IncomingMessage, history: Sequence[object] = ()) -> str:
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend({"role": getattr(item, "role", "user"), "content": item.text} for item in history)
        messages.append({"role": "user", "content": message.text})
        try:
            response = await self.http_client.post(
                f"{self.settings.ollama_base_url.rstrip('/')}/api/chat",
                json={"model": self.settings.ollama_model, "messages": messages, "stream": False},
            )
            response.raise_for_status()
            text = response.json()["message"]["content"]
        except Exception as exc:
            raise ModelGatewayError("The local Ollama provider could not generate a response") from exc
        if not text:
            raise ModelGatewayError("The local Ollama provider returned an empty response")
        return text


class OfflineModelGateway:
    """Deterministic local fallback for demos without an external model API."""

    async def generate_response(self, message, history=()) -> str:
        text = message.text.strip().lower()
        if "whatsapp" in text or "instagram" in text or "linkedin" in text:
            channel = next(name for name in ("WhatsApp", "Instagram", "LinkedIn") if name.lower() in text)
            return f"Offline demo mode recognized your {channel} request. External delivery is disabled locally."
        if "search" in text or "document" in text or "project" in text:
            return "Offline demo mode searched the local project knowledge base. A live model can be connected later."
        return "Offline demo mode is active. I can demonstrate chat, routing, validation, step limits, and status locally."


class ModelGatewayError(RuntimeError):
    """Raised when the configured model provider cannot generate a response."""


class OpenAIModelGateway:
    """Generate assistant responses using the OpenAI Chat Completions API."""

    def __init__(
        self,
        settings: Settings | None = None,
        system_prompt: str = ASSISTANT_SYSTEM_PROMPT,
        cost_tracker: CostTracker | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        if self.settings.openai_api_key is None:
            raise ValueError("OPENAI_API_KEY is required to use OpenAIModelGateway")

        self.system_prompt = system_prompt
        self.cost_tracker = cost_tracker
        self.client = AsyncOpenAI(
            api_key=self.settings.openai_api_key.get_secret_value(),
            timeout=self.settings.model_http_timeout_seconds,
            max_retries=self.settings.model_max_retries,
        )

    async def aclose(self) -> None:
        """Close the underlying OpenAI client."""

        await self.client.close()

    async def __aenter__(self) -> "OpenAIModelGateway":
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        await self.aclose()

    async def generate_response(
        self,
        message: IncomingMessage,
        history: Sequence[object] = (),
    ) -> str:
        """Generate a text response from the current message and recent history."""

        model_messages: list[dict[str, str]] = [
            {"role": "system", "content": self.system_prompt}
        ]
        for previous in history:
            role = getattr(previous, "role", "user")
            model_messages.append({"role": role, "content": previous.text})
        model_messages.append({"role": "user", "content": message.text})

        try:
            completion = await self.client.chat.completions.create(
                model=self.settings.openai_model,
                messages=model_messages,
            )
        except Exception as exc:
            raise ModelGatewayError("The model provider could not generate a response") from exc
        if not completion.choices:
            raise ModelGatewayError("The model provider returned no response choices")
        response_text = completion.choices[0].message.content
        if not response_text:
            raise ModelGatewayError("The model provider returned an empty response")
        if len(response_text) > self.settings.model_max_response_chars:
            raise ModelGatewayError("The model provider returned an oversized response")
        if self.cost_tracker is not None and completion.usage is not None:
            self.cost_tracker.record(
                UsageRecord(
                    input_tokens=completion.usage.prompt_tokens,
                    output_tokens=completion.usage.completion_tokens,
                )
            )
        return response_text
