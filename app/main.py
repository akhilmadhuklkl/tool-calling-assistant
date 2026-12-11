"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api import health_router, instagram_router, linkedin_router, whatsapp_router


app = FastAPI(title="Multi-Channel AI Assistant")
app.include_router(whatsapp_router)
app.include_router(instagram_router)
app.include_router(linkedin_router)
app.include_router(health_router)
