"""Tests for incoming-user authorization."""

from app.core.authorization import AllowlistAuthorization
from app.models.identity import UserIdentity
from app.models.messages import Platform


def test_no_allowlist_allows_local_development_users():
    policy = AllowlistAuthorization()
    user = UserIdentity(platform=Platform.WHATSAPP, external_user_id="user-1")

    assert policy.is_allowed(user) is True


def test_allowlist_blocks_unknown_users():
    policy = AllowlistAuthorization({"whatsapp:approved-user"})
    blocked = UserIdentity(platform=Platform.WHATSAPP, external_user_id="unknown-user")
    approved = UserIdentity(platform=Platform.WHATSAPP, external_user_id="approved-user")

    assert policy.is_allowed(blocked) is False
    assert policy.is_allowed(approved) is True
