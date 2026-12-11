"""Application health endpoints."""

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
