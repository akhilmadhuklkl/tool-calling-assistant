from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from app.core.config import Settings
from app.core.cost_tracking import CostTracker, TokenPricing
from app.models.messages import IncomingMessage, Platform
from app.services.model_gateway import ModelGatewayError, OpenAIModelGateway
from pydantic import SecretStr


def _message(text: str = "Hello") -> IncomingMessage:
    return IncomingMessage(
        platform=Platform.WHATSAPP,
        external_message_id="message-1",
        conversation_id="conversation-1",
        sender_id="sender-1",
        text=text,
        received_at=datetime.now(UTC),
    )


class FakeCompletions:
    def __init__(self, completion):
        self.completion = completion
        self.messages = None

    async def create(self, *, model, messages):
        self.messages = (model, messages)
        return self.completion


class FakeClient:
    def __init__(self, completion):
        self.chat = SimpleNamespace(completions=FakeCompletions(completion))


@pytest.mark.asyncio
async def test_gateway_builds_prompt_and_records_usage():
    completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="Hi there"))],
        usage=SimpleNamespace(prompt_tokens=10, completion_tokens=4),
    )
    client = FakeClient(completion)
    tracker = CostTracker(TokenPricing(input_per_million=1.0, output_per_million=1.0))
    gateway = OpenAIModelGateway(
        settings=Settings(openai_api_key=SecretStr("test-key")),
        system_prompt="Be concise.",
        cost_tracker=tracker,
    )
    gateway.client = client

    result = await gateway.generate_response(_message(), [SimpleNamespace(role="user", text="Earlier")])

    assert result == "Hi there"
    model, messages = client.chat.completions.messages
    assert model == "gpt-4o-mini"
    assert messages == [
        {"role": "system", "content": "Be concise."},
        {"role": "user", "content": "Earlier"},
        {"role": "user", "content": "Hello"},
    ]
    assert tracker.usage.input_tokens == 10
    assert tracker.usage.output_tokens == 4


@pytest.mark.asyncio
async def test_gateway_rejects_empty_model_response():
    completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=""))],
        usage=None,
    )
    gateway = OpenAIModelGateway(settings=Settings(openai_api_key="test-key"))
    gateway.client = FakeClient(completion)

    with pytest.raises(ModelGatewayError, match="empty response"):
        await gateway.generate_response(_message())


@pytest.mark.asyncio
async def test_gateway_rejects_response_without_choices():
    completion = SimpleNamespace(choices=[], usage=None)
    gateway = OpenAIModelGateway(settings=Settings(openai_api_key="test-key"))
    gateway.client = FakeClient(completion)

    with pytest.raises(ModelGatewayError, match="no response choices"):
        await gateway.generate_response(_message())


@pytest.mark.asyncio
async def test_gateway_accepts_response_without_usage_metadata():
    completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="No usage"))],
        usage=None,
    )
    tracker = CostTracker(TokenPricing(input_per_million=1.0, output_per_million=1.0))
    gateway = OpenAIModelGateway(
        settings=Settings(openai_api_key="test-key"),
        cost_tracker=tracker,
    )
    gateway.client = FakeClient(completion)

    assert await gateway.generate_response(_message()) == "No usage"
    assert tracker.usage.input_tokens == 0
    assert tracker.usage.output_tokens == 0


@pytest.mark.asyncio
async def test_gateway_rejects_oversized_response():
    completion = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="x" * 101))],
        usage=None,
    )
    gateway = OpenAIModelGateway(
        settings=Settings(openai_api_key="test-key", model_max_response_chars=100)
    )
    gateway.client = FakeClient(completion)

    with pytest.raises(ModelGatewayError, match="oversized"):
        await gateway.generate_response(_message())


@pytest.mark.asyncio
async def test_gateway_normalizes_provider_failures():
    class FailingCompletions:
        async def create(self, **kwargs):
            raise TimeoutError("provider timeout")

    gateway = OpenAIModelGateway(settings=Settings(openai_api_key="test-key"))
    gateway.client = SimpleNamespace(chat=SimpleNamespace(completions=FailingCompletions()))

    with pytest.raises(ModelGatewayError, match="could not generate") as error:
        await gateway.generate_response(_message())

    assert isinstance(error.value.__cause__, TimeoutError)


def test_gateway_requires_api_key():
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        OpenAIModelGateway(settings=Settings())


def test_gateway_passes_timeout_and_retry_settings_to_openai(monkeypatch):
    captured = {}

    class FakeOpenAI:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr("app.services.model_gateway.AsyncOpenAI", FakeOpenAI)

    OpenAIModelGateway(
        settings=Settings(
            openai_api_key="test-key",
            model_http_timeout_seconds=45,
            model_max_retries=4,
        )
    )

    assert captured["timeout"] == 45
    assert captured["max_retries"] == 4


@pytest.mark.asyncio
async def test_gateway_context_manager_closes_client(monkeypatch):
    closed = False

    class FakeOpenAI:
        def __init__(self, **kwargs):
            pass

        async def close(self):
            nonlocal closed
            closed = True

    monkeypatch.setattr("app.services.model_gateway.AsyncOpenAI", FakeOpenAI)

    async with OpenAIModelGateway(settings=Settings(openai_api_key="test-key")):
        pass

    assert closed
