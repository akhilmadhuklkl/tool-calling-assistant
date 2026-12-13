from app.main import create_app
from fastapi.testclient import TestClient


def test_app_factory_registers_health_routes():
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
