"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for local development and API integrations."""

    app_name: str = "Multi-Channel AI Assistant"
    app_environment: str = "development"
    log_level: str = "INFO"
    max_agent_steps: int = Field(default=5, ge=1, le=5)
    tool_timeout_seconds: float = Field(default=10.0, gt=0, le=60)
    tool_max_retries: int = Field(default=1, ge=0, le=3)
    tool_max_result_chars: int = Field(default=20_000, ge=100, le=1_000_000)
    channel_http_timeout_seconds: float = Field(default=10.0, gt=0, le=60)
    model_http_timeout_seconds: float = Field(default=30.0, gt=0, le=120)
    model_max_retries: int = Field(default=2, ge=0, le=5)
    model_max_response_chars: int = Field(default=10_000, ge=100, le=100_000)
    conversation_max_turns: int = Field(default=20, ge=1, le=100)
    conversation_max_chars: int = Field(default=40_000, ge=1_000, le=1_000_000)
    webhook_max_body_bytes: int = Field(default=1_000_000, ge=1_024, le=10_000_000)

    whatsapp_allowed_users: str = ""
    whatsapp_rate_limit_requests: int = Field(default=20, ge=1, le=10_000)
    whatsapp_rate_limit_window_seconds: float = Field(default=60.0, gt=0, le=86_400)

    instagram_allowed_users: str = ""
    instagram_rate_limit_requests: int = Field(default=20, ge=1, le=10_000)
    instagram_rate_limit_window_seconds: float = Field(default=60.0, gt=0, le=86_400)

    linkedin_allowed_users: str = ""
    linkedin_rate_limit_requests: int = Field(default=20, ge=1, le=10_000)
    linkedin_rate_limit_window_seconds: float = Field(default=60.0, gt=0, le=86_400)

    gemini_api_key: SecretStr | None = None
    gemini_model: str = "gemini-2.5-flash"
    model_provider: str = "gemini"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.2"
    # Legacy compatibility for the isolated OpenAI gateway and old integrations.
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-4o-mini"

    whatsapp_verify_token: SecretStr | None = None
    meta_app_secret: SecretStr | None = None
    whatsapp_access_token: SecretStr | None = None
    whatsapp_phone_number_id: str | None = None
    whatsapp_graph_api_version: str = "v27.0"

    instagram_access_token: SecretStr | None = None
    instagram_account_id: str | None = None
    instagram_verify_token: SecretStr | None = None
    instagram_graph_api_version: str = "v27.0"

    linkedin_client_id: str | None = None
    linkedin_client_secret: SecretStr | None = None
    linkedin_redirect_uri: str | None = None
    linkedin_access_token: SecretStr | None = None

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
