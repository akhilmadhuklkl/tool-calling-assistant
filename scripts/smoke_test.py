"""Small local API smoke test using FastAPI's in-process client."""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app


def main() -> None:
    client = TestClient(app)

    paths = set(client.get("/openapi.json").json()["paths"])
    assert {
        "/health",
        "/ready",
        "/diagnostics",
        "/integration-status",
        "/webhooks/whatsapp",
        "/webhooks/instagram",
        "/webhooks/linkedin",
        "/integrations/linkedin/authorize",
        "/integrations/linkedin/share",
    }.issubset(paths)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    diagnostics = client.get("/diagnostics")
    assert diagnostics.status_code == 200
    assert "python_version" in diagnostics.json()
    assert diagnostics.json()["available_tools"] == [
        "document_search",
        "github_project",
        "task_management",
    ]

    readiness = client.get("/ready")
    if get_settings().gemini_api_key:
        assert readiness.status_code == 200
        assert readiness.json()["status"] == "ready"
    else:
        assert readiness.status_code == 503
        assert readiness.json() == {"status": "not_ready", "missing": ["GEMINI_API_KEY"]}

    integration_status = client.get("/integration-status")
    assert integration_status.status_code == 200
    status = integration_status.json()
    assert set(status) == {"gemini", "whatsapp", "instagram", "linkedin"}
    assert all(set(details) == {"configured", "missing"} for details in status.values())
    assert all(isinstance(details["missing"], list) for details in status.values())
    assert "access-token" not in integration_status.text

    unsigned_webhook = client.post("/webhooks/whatsapp", content=b'{"entry":[]}')
    assert unsigned_webhook.status_code == 403

    unsigned_instagram_webhook = client.post("/webhooks/instagram", content=b'{"entry":[]}')
    assert unsigned_instagram_webhook.status_code == 403

    unsupported_linkedin_webhook = client.post("/webhooks/linkedin", content=b"{}")
    assert unsupported_linkedin_webhook.status_code == 501
    assert "not enabled" in unsupported_linkedin_webhook.json()["detail"]

    linkedin_authorize = client.get("/integrations/linkedin/authorize?state=smoke-state")
    assert linkedin_authorize.status_code == 503

    blank_state = client.get("/integrations/linkedin/authorize?state=%20")
    assert blank_state.status_code == 422

    linkedin_share = client.post(
        "/integrations/linkedin/share",
        json={
            "author_urn": "urn:li:person:smoke",
            "text": "Smoke test",
            "confirmed": True,
        },
    )
    assert linkedin_share.status_code == 503

    unconfirmed_share = client.post(
        "/integrations/linkedin/share",
        json={
            "author_urn": "urn:li:person:smoke",
            "text": "Smoke test",
            "confirmed": False,
        },
    )
    assert unconfirmed_share.status_code == 400
    assert unconfirmed_share.json()["detail"] == "Explicit confirmation is required"

    print("API smoke test passed.")


if __name__ == "__main__":
    main()
