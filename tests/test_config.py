import pytest
from app.core.config import Settings
from pydantic import ValidationError


def test_channel_http_timeout_can_be_configured():
    settings = Settings(channel_http_timeout_seconds=4.5)

    assert settings.channel_http_timeout_seconds == 4.5


def test_model_http_timeout_can_be_configured():
    settings = Settings(model_http_timeout_seconds=45)

    assert settings.model_http_timeout_seconds == 45


def test_model_max_retries_can_be_configured():
    settings = Settings(model_max_retries=4)

    assert settings.model_max_retries == 4


def test_model_response_limit_can_be_configured():
    settings = Settings(model_max_response_chars=20_000)

    assert settings.model_max_response_chars == 20_000


def test_tool_result_limit_can_be_configured():
    settings = Settings(tool_max_result_chars=500)

    assert settings.tool_max_result_chars == 500


def test_conversation_limits_can_be_configured():
    settings = Settings(conversation_max_turns=40, conversation_max_chars=80_000)

    assert settings.conversation_max_turns == 40
    assert settings.conversation_max_chars == 80_000


def test_webhook_body_limit_can_be_configured():
    settings = Settings(webhook_max_body_bytes=2_000_000)

    assert settings.webhook_max_body_bytes == 2_000_000


@pytest.mark.parametrize("value", [0, -1, 60.1])
def test_channel_http_timeout_must_be_positive_and_bounded(value):
    with pytest.raises(ValidationError):
        Settings(channel_http_timeout_seconds=value)


@pytest.mark.parametrize("value", [0, -1, 120.1])
def test_model_http_timeout_must_be_positive_and_bounded(value):
    with pytest.raises(ValidationError):
        Settings(model_http_timeout_seconds=value)


@pytest.mark.parametrize("value", [-1, 5.1, 6])
def test_model_max_retries_must_be_bounded(value):
    with pytest.raises(ValidationError):
        Settings(model_max_retries=value)
