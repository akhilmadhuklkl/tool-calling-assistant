"""User-facing error messages adapted to each supported platform."""

from app.models.messages import Platform


def format_tool_error(platform: Platform, error_type: str, detail: str) -> str:
    """Convert an internal tool error into a concise channel-safe response."""

    platform_prefix = {
        Platform.WHATSAPP: "WhatsApp assistant",
        Platform.INSTAGRAM: "Instagram assistant",
        Platform.LINKEDIN: "LinkedIn assistant",
    }[platform]

    message_by_type = {
        "invalid_arguments": "I need a little more information to complete that request.",
        "unknown_tool": "I cannot perform that type of request yet.",
        "tool_unavailable": "That capability is not available right now.",
        "tool_timeout": "That service took too long to respond. Please try again shortly.",
        "api_error": "The connected service could not be reached. Please try again later.",
        "tool_error": "Something went wrong while processing that request.",
    }
    safe_message = message_by_type.get(error_type, "I could not complete that request.")
    return f"{platform_prefix}: {safe_message}"
