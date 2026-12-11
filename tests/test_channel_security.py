"""Tests for platform-specific security configuration."""

from app.core.channel_security import allowed_users_for, parse_allowed_users, rate_limit_for
from app.core.config import Settings
from app.models.messages import Platform


def test_allowed_user_list_is_parsed_and_trimmed():
    assert parse_allowed_users(" user-1, user-2 ,, ") == {"user-1", "user-2"}
    assert parse_allowed_users("") is None


def test_allowlists_are_platform_specific():
    settings = Settings(
        whatsapp_allowed_users="wa-1",
        instagram_allowed_users="ig-1",
    )

    assert allowed_users_for(settings, Platform.WHATSAPP) == {"wa-1"}
    assert allowed_users_for(settings, Platform.INSTAGRAM) == {"ig-1"}
    assert allowed_users_for(settings, Platform.LINKEDIN) is None


def test_rate_limits_are_platform_specific():
    settings = Settings(
        whatsapp_rate_limit_requests=5,
        whatsapp_rate_limit_window_seconds=30,
    )

    assert rate_limit_for(settings, Platform.WHATSAPP) == (5, 30)
    assert rate_limit_for(settings, Platform.INSTAGRAM) == (20, 60)
