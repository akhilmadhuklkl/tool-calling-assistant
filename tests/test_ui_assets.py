from app.main import create_app
from fastapi.testclient import TestClient


def test_mission_control_assets_are_served():
    client = TestClient(create_app())

    page = client.get("/ui/")
    script = client.get("/ui/app.js")
    badge_style = client.get("/ui/tool-badge.css")

    assert page.status_code == 200
    assert "AI Mission Control" in page.text
    assert script.status_code == 200
    assert "/chat" in script.text
    assert badge_style.status_code == 200
    assert ".tool-badge" in badge_style.text
