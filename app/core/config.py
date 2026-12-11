"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for local development and API integrations."""

    app_name: str = "Multi-Channel AI Assistant"
    app_environment: str = "development"
    log_level: str = "INFO"
    max_agent_steps: int = Field(default=5, ge=1, le=5)

    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4o-mini"

    whatsapp_verify_token: SecretStr | None = None
    whatsapp_access_token: SecretStr | None = None
    whatsapp_phone_number_id: str | None = None

    instagram_access_token: SecretStr | None = None
    instagram_account_id: str | None = None

    linkedin_client_id: str | None = None
    linkedin_client_secret: SecretStr | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return one cached settings instance for the application."""

    return Settings()
