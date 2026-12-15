from app.core.config import Settings
from app.main import build_default_assistant, create_app
from fastapi.testclient import TestClient


def test_app_factory_registers_health_routes():
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_app_factory_serves_mission_control_ui():
    response = TestClient(create_app()).get("/ui/")

    assert response.status_code == 200
    assert "AI MISSION CONTROL" in response.text
    assert "/ui/app.js" in response.text


def test_mission_control_escapes_chat_text_before_rendering():
    response = TestClient(create_app()).get("/ui/app.js")

    assert response.status_code == 200
    assert "escapeHtml" in response.text
    assert "${escapeHtml(item.text)}" in response.text


def test_app_factory_registers_all_public_route_groups():
    paths = set(create_app().openapi()["paths"])

    assert {"/health", "/ready", "/diagnostics", "/integration-status"}.issubset(paths)
    assert "/chat" in paths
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


def test_default_assistant_is_optional_without_model_credentials(monkeypatch):
    monkeypatch.setattr("app.main.get_settings", lambda: Settings())

    assert build_default_assistant() is None


def test_app_factory_closes_async_services_on_shutdown():
    class Service:
        def __init__(self):
            self.closed = 0

        async def aclose(self):
            self.closed += 1

    whatsapp_service = Service()
    instagram_service = Service()
    linkedin_client = Service()

    with TestClient(create_app(whatsapp_service, instagram_service, linkedin_client)):
        pass

    assert whatsapp_service.closed == 1
    assert instagram_service.closed == 1
    assert linkedin_client.closed == 1


def test_app_factory_closes_shared_service_only_once():
    class Service:
        def __init__(self):
            self.closed = 0

        async def aclose(self):
            self.closed += 1

    service = Service()

    with TestClient(create_app(service, service, service)):
        pass

    assert service.closed == 1


def test_app_factory_closes_remaining_services_after_shutdown_error():
    class Service:
        def __init__(self, should_fail=False):
            self.closed = 0
            self.should_fail = should_fail

        async def aclose(self):
            self.closed += 1
            if self.should_fail:
                raise RuntimeError("close failed")

    failing_service = Service(should_fail=True)
    healthy_service = Service()

    try:
        with TestClient(create_app(failing_service, healthy_service, None)):
            pass
    except RuntimeError as error:
        assert str(error) == "close failed"
    else:
        raise AssertionError("shutdown error was not raised")

    assert failing_service.closed == 1
    assert healthy_service.closed == 1
