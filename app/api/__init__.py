"""HTTP API routes and webhook endpoints."""

from app.api.whatsapp import router as whatsapp_router
from app.api.instagram import router as instagram_router

__all__ = ["instagram_router", "whatsapp_router"]
