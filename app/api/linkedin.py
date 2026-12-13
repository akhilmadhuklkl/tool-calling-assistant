"""LinkedIn routes limited to officially supported capabilities."""

from fastapi import APIRouter, HTTPException, Query, Request

from app.channels.linkedin_client import LinkedInClient
from app.core.config import get_settings

router = APIRouter(tags=["linkedin"])


@router.get("/integrations/linkedin/authorize")
async def linkedin_authorize(state: str = Query(min_length=1, max_length=256)) -> dict[str, str]:
    """Return the approved LinkedIn OAuth authorization URL."""

    try:
        url = LinkedInClient(get_settings()).authorization_url(state)
    except ValueError as error:
        raise HTTPException(status_code=503, detail="LinkedIn OAuth is not configured") from error
    return {"authorization_url": url}


@router.post("/webhooks/linkedin", status_code=501)
async def receive_linkedin_event(request: Request) -> dict[str, str]:
    """Reject unsupported generic LinkedIn webhook automation explicitly."""

    await request.body()
    raise HTTPException(
        status_code=501,
        detail=(
            "Generic LinkedIn personal-message webhooks are not enabled. "
            "Use approved OAuth and sharing capabilities instead."
        ),
    )
