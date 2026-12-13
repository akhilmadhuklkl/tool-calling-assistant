import pytest
from app.core.config import Settings
from pydantic import ValidationError


def test_channel_http_timeout_can_be_configured():
    settings = Settings(channel_http_timeout_seconds=4.5)

    assert settings.channel_http_timeout_seconds == 4.5


@pytest.mark.parametrize("value", [0, -1, 60.1])
def test_channel_http_timeout_must_be_positive_and_bounded(value):
    with pytest.raises(ValidationError):
        Settings(channel_http_timeout_seconds=value)
