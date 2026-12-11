"""Tests for cross-platform identities."""

from app.models.identity import ConversationIdentity, UserIdentity
from app.models.messages import Platform


def test_user_identity_key_includes_platform():
    whatsapp_user = UserIdentity(platform=Platform.WHATSAPP, external_user_id="123")
    instagram_user = UserIdentity(platform=Platform.INSTAGRAM, external_user_id="123")

    assert whatsapp_user.key == "whatsapp:123"
    assert instagram_user.key == "instagram:123"
    assert whatsapp_user.key != instagram_user.key


def test_conversation_identity_key_includes_platform():
    user = UserIdentity(platform=Platform.LINKEDIN, external_user_id="member-1")
    conversation = ConversationIdentity(
        platform=Platform.LINKEDIN,
        external_conversation_id="thread-1",
        user=user,
    )

    assert conversation.key == "linkedin:thread-1"
