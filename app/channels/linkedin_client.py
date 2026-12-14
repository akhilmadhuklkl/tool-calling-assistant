"""Officially supported LinkedIn OAuth and sharing capabilities."""

from urllib.parse import urlencode

import httpx

from app.core.config import Settings, get_settings


class LinkedInClient:
    """Handle approved LinkedIn member authorization and text sharing."""

    max_post_text_chars = 10_000

    authorization_endpoint = "https://www.linkedin.com/oauth/v2/authorization"
    token_endpoint = "https://www.linkedin.com/oauth/v2/accessToken"
    share_endpoint = "https://api.linkedin.com/v2/ugcPosts"
    scopes = ("openid", "profile", "email", "w_member_social")

    def __init__(
        self,
        settings: Settings | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self._owns_http_client = http_client is None
        self.http_client = httpx.AsyncClient(
            timeout=self.settings.channel_http_timeout_seconds
        ) if http_client is None else http_client

    async def aclose(self) -> None:
        """Close the HTTP client when this instance created it."""

        if self._owns_http_client:
            await self.http_client.aclose()

    async def __aenter__(self) -> "LinkedInClient":
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        await self.aclose()

    def authorization_url(self, state: str) -> str:
        """Build the OAuth URL for explicit member authorization."""

        if not state.strip() or len(state) > 256:
            raise ValueError("LinkedIn OAuth state must contain 1 to 256 characters")
        if (
            not self.settings.linkedin_client_id
            or not self.settings.linkedin_client_id.strip()
            or not self.settings.linkedin_redirect_uri
            or not self.settings.linkedin_redirect_uri.strip()
        ):
            raise ValueError("LinkedIn client ID and redirect URI are required")
        query = urlencode(
            {
                "response_type": "code",
                "client_id": self.settings.linkedin_client_id,
                "redirect_uri": self.settings.linkedin_redirect_uri,
                "state": state,
                "scope": " ".join(self.scopes),
            }
        )
        return f"{self.authorization_endpoint}?{query}"

    async def publish_text(self, author_urn: str, text: str, confirmed: bool = False) -> dict:
        """Publish a text post only after explicit user confirmation."""

        access_token = self.settings.linkedin_access_token
        if access_token is None or not access_token.get_secret_value().strip():
            raise ValueError("LinkedIn access token is required")
        if not confirmed:
            raise PermissionError("Explicit confirmation is required before publishing")
        if (
            not author_urn.strip()
            or len(author_urn) > 512
            or not text.strip()
            or len(text) > self.max_post_text_chars
        ):
            raise ValueError("LinkedIn author URN and post text are required")

        payload = {
            "author": author_urn,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
        }
        result = await self.http_client.post(
            self.share_endpoint,
            headers={
                "Authorization": f"Bearer {access_token.get_secret_value()}",
                "X-Restli-Protocol-Version": "2.0.0",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        result.raise_for_status()
        if not result.content:
            return {"status": "published"}
        response_payload = result.json()
        if not isinstance(response_payload, dict):
            raise ValueError("LinkedIn API response must be a JSON object")
        return response_payload

    async def exchange_code(self, code: str) -> dict:
        """Exchange an approved OAuth authorization code for tokens."""

        if not code.strip() or len(code) > 2048:
            raise ValueError("LinkedIn authorization code is required")
        if (
            not self.settings.linkedin_client_id
            or not self.settings.linkedin_client_id.strip()
            or self.settings.linkedin_client_secret is None
            or not self.settings.linkedin_client_secret.get_secret_value().strip()
        ):
            raise ValueError("LinkedIn client credentials are required")
        if not self.settings.linkedin_redirect_uri or not self.settings.linkedin_redirect_uri.strip():
            raise ValueError("LinkedIn redirect URI is required")

        result = await self.http_client.post(
            self.token_endpoint,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": self.settings.linkedin_client_id,
                "client_secret": self.settings.linkedin_client_secret.get_secret_value(),
                "redirect_uri": self.settings.linkedin_redirect_uri,
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        result.raise_for_status()
        token_response = result.json()
        if not isinstance(token_response, dict) or not str(token_response.get("access_token", "")).strip():
            raise ValueError("LinkedIn token response did not contain an access token")
        return token_response
