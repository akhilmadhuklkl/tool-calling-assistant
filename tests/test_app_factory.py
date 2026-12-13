from app.main import create_app
from fastapi.testclient import TestClient


def test_app_factory_registers_health_routes():
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_app_factory_registers_all_public_route_groups():
    paths = set(create_app().openapi()["paths"])

    assert {"/health", "/ready", "/diagnostics", "/integration-status"}.issubset(paths)
    assert {"/webhooks/whatsapp", "/webhooks/instagram", "/webhooks/linkedin"}.issubset(paths)
    assert {
        "/integrations/linkedin/authorize",
        "/integrations/linkedin/share",
    }.issubset(paths)


def test_app_factory_accepts_webhook_services():
    whatsapp_service = object()
    instagram_service = object()
    linkedin_client = object()

    application = create_app(whatsapp_service, instagram_service, linkedin_client)

    assert application.state.whatsapp_service is whatsapp_service
    assert application.state.instagram_service is instagram_service
    assert application.state.linkedin_client is linkedin_client
