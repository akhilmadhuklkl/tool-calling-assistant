"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import chat_router, health_router, instagram_router, linkedin_router, whatsapp_router
from app.channels.instagram_client import InstagramClient
from app.channels.linkedin_client import LinkedInClient
from app.channels.whatsapp_client import WhatsAppClient
from app.core.config import get_settings
from app.services.assistant import AssistantBackend
from app.services.instagram_webhook import InstagramWebhookService
from app.services.model_gateway import GeminiModelGateway, OllamaModelGateway, OfflineModelGateway
from app.services.tool_executor import RegistryToolExecutor
from app.services.tool_selection import GeminiToolSelector
from app.services.whatsapp_webhook import WhatsAppWebhookService
from app.tools.default_handlers import build_default_handlers


def build_default_assistant():
    """Build the model-backed assistant when local credentials are available."""

    try:
        settings = get_settings()
        provider = settings.model_provider.lower()
        gateway = {"ollama": lambda: OllamaModelGateway(settings), "offline": OfflineModelGateway}.get(
            provider, lambda: GeminiModelGateway(settings)
        )()
        selector = GeminiToolSelector(settings) if provider == "gemini" else None
        return AssistantBackend(
            gateway,
            settings=settings,
            selector=selector,
            executor=RegistryToolExecutor(
                handlers=build_default_handlers(),
                settings=settings,
            ),
        )
    except ValueError:
        return None


def build_default_channel_services(assistant_backend, settings):
    """Attach channel services only when their complete credentials exist."""
    def present(value):
        return value is not None and bool(value.get_secret_value().strip()) if hasattr(value, "get_secret_value") else bool(value and value.strip())

    whatsapp = None
    if present(settings.meta_app_secret) and present(settings.whatsapp_access_token) and present(settings.whatsapp_phone_number_id):
        whatsapp = WhatsAppWebhookService(assistant_backend, WhatsAppClient(settings), settings=settings)
    instagram = None
    if present(settings.meta_app_secret) and present(settings.instagram_access_token) and present(settings.instagram_account_id):
        instagram = InstagramWebhookService(assistant_backend, InstagramClient(settings), settings=settings)
    linkedin = LinkedInClient(settings) if present(settings.linkedin_access_token) else None
    return whatsapp, instagram, linkedin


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


_settings = get_settings()
_assistant = build_default_assistant()
_whatsapp, _instagram, _linkedin = build_default_channel_services(_assistant, _settings) if _assistant else (None, None, None)
app = create_app(
    whatsapp_service=_whatsapp,
    instagram_service=_instagram,
    linkedin_client=_linkedin,
    assistant_backend=_assistant,
)
