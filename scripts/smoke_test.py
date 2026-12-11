"""Small local API smoke test using FastAPI's in-process client."""

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    diagnostics = client.get("/diagnostics")
    assert diagnostics.status_code == 200
    assert "python_version" in diagnostics.json()

    unsigned_webhook = client.post("/webhooks/whatsapp", content=b'{"entry":[]}')
    assert unsigned_webhook.status_code == 403

    print("API smoke test passed.")


if __name__ == "__main__":
    main()
