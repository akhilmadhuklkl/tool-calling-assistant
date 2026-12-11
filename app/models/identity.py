"""Cross-platform user and conversation identity models."""

from pydantic import BaseModel, Field

from app.models.messages import Platform


class UserIdentity(BaseModel):
    """Stable application identity for a platform-specific sender."""

    platform: Platform
    external_user_id: str = Field(min_length=1)
    display_name: str | None = None

    @property
    def key(self) -> str:
        """Return a collision-resistant identity key."""

        return f"{self.platform.value}:{self.external_user_id}"


class ConversationIdentity(BaseModel):
    """Stable application identity for a platform conversation."""

    platform: Platform
    external_conversation_id: str = Field(min_length=1)
    user: UserIdentity

    @property
    def key(self) -> str:
        """Return a collision-resistant conversation key."""

        return f"{self.platform.value}:{self.external_conversation_id}"
