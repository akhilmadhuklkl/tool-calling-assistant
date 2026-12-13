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
