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
    }
