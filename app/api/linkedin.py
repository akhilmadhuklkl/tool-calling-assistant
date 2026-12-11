"""LinkedIn routes limited to officially supported capabilities."""

from fastapi import APIRouter, HTTPException, Request


router = APIRouter(tags=["linkedin"])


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
