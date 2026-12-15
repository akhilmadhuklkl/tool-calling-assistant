import asyncio

from app.core.config import Settings
from app.main import build_default_channel_services


class StubBackend:
    async def handle_message(self, message):
        raise AssertionError("not called")


def test_channels_stay_disabled_without_complete_credentials():
    whatsapp, instagram, linkedin = build_default_channel_services(StubBackend(), Settings())

    assert whatsapp is None
    assert instagram is None
    assert linkedin is None


def test_channels_activate_with_complete_credentials():
    settings = Settings(
        meta_app_secret="meta-secret",
        whatsapp_access_token="whatsapp-token",
        whatsapp_phone_number_id="phone-id",
        instagram_access_token="instagram-token",
        instagram_account_id="account-id",
        linkedin_access_token="linkedin-token",
    )
    whatsapp, instagram, linkedin = build_default_channel_services(StubBackend(), settings)

    assert whatsapp is not None
    assert instagram is not None
    assert linkedin is not None
    asyncio.run(whatsapp.sender.aclose())
    asyncio.run(instagram.sender.aclose())
    asyncio.run(linkedin.aclose())
