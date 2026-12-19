"""Application health endpoints."""

import sys

from fastapi import APIRouter, Response

from app.core.config import get_settings
from app.tools.definitions import tool_definitions

router = APIRouter(tags=["health"])


def _present(value) -> bool:
    """Return whether a plain or secret setting contains non-whitespace text."""

    if value is None:
        return False
    secret_value = value.get_secret_value() if hasattr(value, "get_secret_value") else value
    return bool(str(secret_value).strip())


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Return basic process availability."""

    return {"status": "ok"}


@router.get("/ready")
async def readiness_check(response: Response) -> dict[str, object]:
    """Report whether the minimum assistant configuration is available."""

    settings = get_settings()
    missing = []
    if settings.model_provider.lower() in {"ollama", "offline"}:
        return {"status": "ready", "missing": []}
    if not _present(settings.gemini_api_key):
        missing.append("GEMINI_API_KEY")

    if missing:
        response.status_code = 503
        return {"status": "not_ready", "missing": missing}
    return {"status": "ready", "missing": []}


@router.get("/diagnostics")
async def diagnostics() -> dict[str, object]:
    """Return safe runtime metadata without secrets."""

    settings = get_settings()
    return {
        "app_name": settings.app_name,
        "environment": settings.app_environment,
        "python_version": sys.version.split()[0],
        "model": "offline-demo" if settings.model_provider.lower() == "offline" else settings.gemini_model,
        "max_agent_steps": settings.max_agent_steps,
        "tool_timeout_seconds": settings.tool_timeout_seconds,
        "tool_max_result_chars": settings.tool_max_result_chars,
        "channel_http_timeout_seconds": settings.channel_http_timeout_seconds,
        "model_http_timeout_seconds": settings.model_http_timeout_seconds,
        "model_max_retries": settings.model_max_retries,
        "model_max_response_chars": settings.model_max_response_chars,
        "conversation_max_turns": settings.conversation_max_turns,
        "conversation_max_chars": settings.conversation_max_chars,
        "webhook_max_body_bytes": settings.webhook_max_body_bytes,
        "available_tools": [item["function"]["name"] for item in tool_definitions()],
    }


@router.get("/integration-status")
async def integration_status() -> dict[str, object]:
    """Report credential presence without returning secret values."""

    settings = get_settings()

    def status(required: dict[str, bool]) -> dict[str, object]:
        missing = [name for name, present in required.items() if not present]
        return {"configured": not missing, "missing": missing}

    return {
        "gemini": status({"GEMINI_API_KEY": _present(settings.gemini_api_key)}),
        "whatsapp": status(
            {
                "META_APP_SECRET": _present(settings.meta_app_secret),
                "WHATSAPP_ACCESS_TOKEN": _present(settings.whatsapp_access_token),
                "WHATSAPP_PHONE_NUMBER_ID": _present(settings.whatsapp_phone_number_id),
                "WHATSAPP_VERIFY_TOKEN": _present(settings.whatsapp_verify_token),
            }
        ),
        "instagram": status(
            {
                "META_APP_SECRET": _present(settings.meta_app_secret),
                "INSTAGRAM_ACCESS_TOKEN": _present(settings.instagram_access_token),
                "INSTAGRAM_ACCOUNT_ID": _present(settings.instagram_account_id),
                "INSTAGRAM_VERIFY_TOKEN": _present(settings.instagram_verify_token),
            }
        ),
        "linkedin": status(
            {
                "LINKEDIN_CLIENT_ID": _present(settings.linkedin_client_id),
                "LINKEDIN_CLIENT_SECRET": _present(settings.linkedin_client_secret),
                "LINKEDIN_REDIRECT_URI": _present(settings.linkedin_redirect_uri),
                "LINKEDIN_ACCESS_TOKEN": _present(settings.linkedin_access_token),
            }
        ),
    }
