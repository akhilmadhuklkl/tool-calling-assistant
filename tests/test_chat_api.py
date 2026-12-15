from app.main import create_app
from fastapi.testclient import TestClient


def test_chat_requires_configured_backend():
    response = TestClient(create_app()).post("/chat", json={"message": "Hello"})

    assert response.status_code == 503
    assert response.json()["detail"] == "Chat assistant is not configured"


def test_chat_delegates_to_assistant_backend():
    class Response:
        conversation_id = "conversation-1"
        text = "Hello from the assistant"
        platform = "whatsapp"

    class Backend:
        def __init__(self):
            self.message = None

        async def handle_message(self, message):
            self.message = message
            return Response()

    backend = Backend()
    response = TestClient(create_app(assistant_backend=backend)).post(
        "/chat",
        json={"message": "Hello", "conversation_id": "conversation-1"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "conversation_id": "conversation-1",
        "text": "Hello from the assistant",
        "platform": "whatsapp",
        "metadata": {},
    }
    assert backend.message.text == "Hello"


def test_chat_rejects_blank_message():
    response = TestClient(create_app()).post("/chat", json={"message": "  "})

    assert response.status_code == 422


def test_chat_hides_backend_failures_from_the_client():
    class FailingBackend:
        async def handle_message(self, message):
            raise RuntimeError("provider details must stay private")

    response = TestClient(create_app(assistant_backend=FailingBackend())).post(
        "/chat", json={"message": "Hello"}
    )

    assert response.status_code == 503
    assert response.json()["detail"] == "Chat assistant is temporarily unavailable"
    assert "provider details" not in response.text
