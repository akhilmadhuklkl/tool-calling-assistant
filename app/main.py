"""FastAPI application entry point."""

from fastapi import FastAPI

from app.api import health_router, instagram_router, linkedin_router, whatsapp_router


def create_app(whatsapp_service=None, instagram_service=None) -> FastAPI:
    """Create the FastAPI application with all public routers registered."""

    application = FastAPI(title="Multi-Channel AI Assistant")
    application.state.whatsapp_service = whatsapp_service
    application.state.instagram_service = instagram_service
    application.include_router(whatsapp_router)
    application.include_router(instagram_router)
    application.include_router(linkedin_router)
    application.include_router(health_router)
    return application


app = create_app()
