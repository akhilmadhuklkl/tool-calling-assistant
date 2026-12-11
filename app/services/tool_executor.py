"""Validated tool execution and structured tool errors."""

from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from pydantic import ValidationError

from app.models.tools import validate_tool_arguments
from app.tools.definitions import TOOL_DEFINITIONS


ToolHandler = Callable[[Any], Awaitable[Mapping[str, Any]]]


class RegistryToolExecutor:
    """Validate tool arguments and dispatch to a registered handler."""

    def __init__(self, handlers: Mapping[str, ToolHandler] | None = None) -> None:
        self.handlers = dict(handlers or {})
        self.known_tools = {
            definition["function"]["name"] for definition in TOOL_DEFINITIONS
        }

    async def execute(
        self,
        name: str,
        arguments: Mapping[str, Any],
    ) -> Mapping[str, Any]:
        """Return a success or error result suitable for the model."""

        try:
            validated_arguments = validate_tool_arguments(name, dict(arguments))
        except ValidationError as error:
            return {
                "ok": False,
                "error_type": "invalid_arguments",
                "message": f"Invalid arguments for {name}: {error}",
            }
        except ValueError as error:
            return {
                "ok": False,
                "error_type": "unknown_tool",
                "message": str(error),
            }

        handler = self.handlers.get(name)
        if handler is None:
            return {
                "ok": False,
                "error_type": "tool_unavailable" if name in self.known_tools else "unknown_tool",
                "message": (
                    f"The tool {name} is currently unavailable."
                    if name in self.known_tools
                    else f"The tool {name} is not registered."
                ),
            }

        try:
            result = await handler(validated_arguments)
        except Exception as error:  # noqa: BLE001 - boundary converts tool failures
            return {
                "ok": False,
                "error_type": "tool_error",
                "message": f"The tool {name} failed: {error}",
            }

        return {"ok": True, "result": dict(result)}
