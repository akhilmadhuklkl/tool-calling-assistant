"""Platform-specific authorization and rate-limit configuration helpers."""

from collections.abc import Container

from app.core.config import Settings
from app.models.messages import Platform


def parse_allowed_users(value: str) -> set[str] | None:
    """Parse comma-separated platform user IDs; empty means no allowlist."""

    users = {item.strip() for item in value.split(",") if item.strip()}
    return users or None


def allowed_users_for(settings: Settings, platform: Platform) -> Container[str] | None:
    """Return the configured allowlist for one platform."""

    values = {
        Platform.WHATSAPP: settings.whatsapp_allowed_users,
        Platform.INSTAGRAM: settings.instagram_allowed_users,
        Platform.LINKEDIN: settings.linkedin_allowed_users,
    }
    return parse_allowed_users(values[platform])


def rate_limit_for(settings: Settings, platform: Platform) -> tuple[int, float]:
    """Return request limit and rolling-window seconds for one platform."""

    values = {
        Platform.WHATSAPP: (
            settings.whatsapp_rate_limit_requests,
            settings.whatsapp_rate_limit_window_seconds,
        ),
        Platform.INSTAGRAM: (
            settings.instagram_rate_limit_requests,
            settings.instagram_rate_limit_window_seconds,
        ),
        Platform.LINKEDIN: (
            settings.linkedin_rate_limit_requests,
            settings.linkedin_rate_limit_window_seconds,
        ),
    }
    return values[platform]
