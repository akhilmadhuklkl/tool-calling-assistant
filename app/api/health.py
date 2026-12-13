"""Application health endpoints."""

import sys

from fastapi import APIRouter, Response

from app.core.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check() -> dict[str, str]:
    """Return basic process availability."""

    return {"status": "ok"}


@router.get("/ready")
async def readiness_check(response: Response) -> dict[str, object]:
    """Report whether the minimum assistant configuration is available."""

    settings = get_settings()
    missing = []
    if settings.openai_api_key is None:
        missing.append("OPENAI_API_KEY")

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
        "model": settings.openai_model,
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
    }


@router.get("/integration-status")
async def integration_status() -> dict[str, object]:
    """Report credential presence without returning secret values."""

    settings = get_settings()

    def status(required: dict[str, bool]) -> dict[str, object]:
        missing = [name for name, present in required.items() if not present]
        return {"configured": not missing, "missing": missing}

    return {
        "openai": status({"OPENAI_API_KEY": settings.openai_api_key is not None}),
        "whatsapp": status(
            {
                "META_APP_SECRET": settings.meta_app_secret is not None,
                "WHATSAPP_ACCESS_TOKEN": settings.whatsapp_access_token is not None,
                "WHATSAPP_PHONE_NUMBER_ID": bool(settings.whatsapp_phone_number_id),
                "WHATSAPP_VERIFY_TOKEN": settings.whatsapp_verify_token is not None,
            }
        ),
        "instagram": status(
            {
                "META_APP_SECRET": settings.meta_app_secret is not None,
                "INSTAGRAM_ACCESS_TOKEN": settings.instagram_access_token is not None,
                "INSTAGRAM_ACCOUNT_ID": bool(settings.instagram_account_id),
                "INSTAGRAM_VERIFY_TOKEN": settings.instagram_verify_token is not None,
            }
        ),
        "linkedin": status(
            {
                "LINKEDIN_CLIENT_ID": bool(settings.linkedin_client_id),
                "LINKEDIN_CLIENT_SECRET": settings.linkedin_client_secret is not None,
                "LINKEDIN_REDIRECT_URI": bool(settings.linkedin_redirect_uri),
                "LINKEDIN_ACCESS_TOKEN": settings.linkedin_access_token is not None,
            }
        ),
    }
