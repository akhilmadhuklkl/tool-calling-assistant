"""LinkedIn routes limited to officially supported capabilities."""

import httpx
from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator

from app.channels.linkedin_client import LinkedInClient
from app.core.config import get_settings
from app.core.logging_config import get_logger

router = APIRouter(tags=["linkedin"])
logger = get_logger(__name__)


class LinkedInShareRequest(BaseModel):
    """Explicitly confirmed LinkedIn text-share request."""

    author_urn: str = Field(min_length=1, max_length=512)
    text: str = Field(min_length=1, max_length=10_000)
    confirmed: bool = False

    @field_validator("author_urn", "text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value cannot be blank")
        return value


@router.get("/integrations/linkedin/authorize")
async def linkedin_authorize(state: str = Query(min_length=1, max_length=256)) -> dict[str, str]:
    """Return the approved LinkedIn OAuth authorization URL."""

    if not state.strip():
        raise HTTPException(status_code=422, detail="State cannot be blank")
    client = LinkedInClient(get_settings())
    try:
        url = client.authorization_url(state)
    except ValueError as error:
        raise HTTPException(status_code=503, detail="LinkedIn OAuth is not configured") from error
    finally:
        await client.aclose()
    return {"authorization_url": url}


@router.post("/integrations/linkedin/share")
async def linkedin_share(request: LinkedInShareRequest, http_request: Request) -> dict:
    """Publish an explicitly confirmed LinkedIn text post."""

    if not request.confirmed:
        raise HTTPException(status_code=400, detail="Explicit confirmation is required")
    client = getattr(http_request.app.state, "linkedin_client", None)
    if client is None:
        raise HTTPException(status_code=503, detail="LinkedIn sharing is not configured")
    try:
        return await client.publish_text(request.author_urn, request.text, confirmed=True)
    except ValueError as error:
        raise HTTPException(status_code=503, detail="LinkedIn sharing is not configured") from error
    except httpx.HTTPError as error:
        raise HTTPException(status_code=503, detail="LinkedIn sharing is temporarily unavailable") from error
    except Exception:  # noqa: BLE001 - API boundary hides internal details
        logger.error("linkedin_sharing_failed")
        raise HTTPException(status_code=503, detail="LinkedIn sharing is temporarily unavailable") from None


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
