"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import chat_router, health_router, instagram_router, linkedin_router, whatsapp_router
from app.core.config import get_settings
from app.services.assistant import AssistantBackend
from app.services.model_gateway import GeminiModelGateway
from app.services.tool_executor import RegistryToolExecutor
from app.services.tool_selection import GeminiToolSelector
from app.tools.default_handlers import build_default_handlers


def build_default_assistant():
    """Build the model-backed assistant when local credentials are available."""

    try:
        settings = get_settings()
        return AssistantBackend(
            GeminiModelGateway(settings),
            settings=settings,
            selector=GeminiToolSelector(settings),
            executor=RegistryToolExecutor(
                handlers=build_default_handlers(),
                settings=settings,
            ),
        )
    except ValueError:
        return None


def create_app(whatsapp_service=None, instagram_service=None, linkedin_client=None, assistant_backend=None) -> FastAPI:
    """Create the FastAPI application with all public routers registered."""

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        yield
        closed = set()
        first_error = None
        for service in (
            application.state.whatsapp_service,
            application.state.instagram_service,
            application.state.linkedin_client,
            application.state.assistant_backend,
        ):
            close = getattr(service, "aclose", None)
            if close is not None and id(service) not in closed:
                closed.add(id(service))
                try:
                    await close()
                except Exception as error:  # noqa: BLE001 - continue closing other services
                    if first_error is None:
                        first_error = error
        if first_error is not None:
            raise first_error

    application = FastAPI(title="Multi-Channel AI Assistant", lifespan=lifespan)
    application.state.whatsapp_service = whatsapp_service
    application.state.instagram_service = instagram_service
    application.state.linkedin_client = linkedin_client
    application.state.assistant_backend = assistant_backend
    application.include_router(chat_router)
    application.include_router(whatsapp_router)
    application.include_router(instagram_router)
    application.include_router(linkedin_router)
    application.include_router(health_router)
    application.mount(
        "/ui",
        StaticFiles(directory=Path(__file__).parent / "ui", html=True),
        name="ui",
    )
    return application


app = create_app(assistant_backend=build_default_assistant())
