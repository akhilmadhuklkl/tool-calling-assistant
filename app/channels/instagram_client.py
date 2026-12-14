"""Instagram Messaging API response client."""

import httpx

from app.core.config import Settings, get_settings
from app.models.responses import OutgoingResponse


class InstagramClient:
    """Send normalized text responses through Instagram messaging."""

    def __init__(
        self,
        settings: Settings | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self._owns_http_client = http_client is None
        self.http_client = http_client or httpx.AsyncClient(
            timeout=self.settings.channel_http_timeout_seconds
        )

    async def aclose(self) -> None:
        """Close the HTTP client when this instance created it."""

        if self._owns_http_client:
            await self.http_client.aclose()

    async def __aenter__(self) -> "InstagramClient":
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        await self.aclose()

    async def send_text(self, response: OutgoingResponse) -> dict:
        """Send a text response to an Instagram user."""

        access_token = self.settings.instagram_access_token
        account_id = self.settings.instagram_account_id
        if access_token is None or not access_token.get_secret_value().strip() or not account_id.strip():
            raise ValueError("Instagram access token and account ID are required")

        url = (
            f"https://graph.instagram.com/{self.settings.instagram_graph_api_version}/"
            f"{account_id}/messages"
        )
        payload = {
            "recipient": {"id": response.recipient_id},
            "message": {"text": response.text},
        }
        result = await self.http_client.post(
            url,
            headers={
                "Authorization": f"Bearer {access_token.get_secret_value()}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        result.raise_for_status()
        response_payload = result.json()
        if not isinstance(response_payload, dict):
            raise ValueError("Instagram API response must be a JSON object")
        return response_payload
