"""OpenAI-backed model gateway for the assistant backend."""

from collections.abc import Sequence

from openai import AsyncOpenAI

from app.core.config import Settings, get_settings
from app.core.prompts import ASSISTANT_SYSTEM_PROMPT
from app.models.messages import IncomingMessage


class OpenAIModelGateway:
    """Generate assistant responses using the OpenAI Chat Completions API."""

    def __init__(
        self,
        settings: Settings | None = None,
        system_prompt: str = ASSISTANT_SYSTEM_PROMPT,
    ) -> None:
        self.settings = settings or get_settings()
        if self.settings.openai_api_key is None:
            raise ValueError("OPENAI_API_KEY is required to use OpenAIModelGateway")

        self.system_prompt = system_prompt
        self.client = AsyncOpenAI(api_key=self.settings.openai_api_key.get_secret_value())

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

        completion = await self.client.chat.completions.create(
            model=self.settings.openai_model,
            messages=model_messages,
        )
        response_text = completion.choices[0].message.content
        if not response_text:
            raise RuntimeError("The model returned an empty response")
        return response_text
