"""Incoming-user authorization policy."""

from collections.abc import Container

from app.models.identity import UserIdentity


class AllowlistAuthorization:
    """Authorize users by their platform-scoped identity key."""

    def __init__(self, allowed_keys: Container[str] | None = None) -> None:
        self.allowed_keys = allowed_keys

    def is_allowed(self, user: UserIdentity) -> bool:
        """Return true when no allowlist is configured or the user is listed."""

        return self.allowed_keys is None or user.key in self.allowed_keys
