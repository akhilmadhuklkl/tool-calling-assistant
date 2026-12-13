"""OpenAI-backed model gateway for the assistant backend."""

from collections.abc import Sequence

from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.core.cost_tracking import CostTracker, UsageRecord
from app.core.prompts import ASSISTANT_SYSTEM_PROMPT
from app.models.messages import IncomingMessage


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
