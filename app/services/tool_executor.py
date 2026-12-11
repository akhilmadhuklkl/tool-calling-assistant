"""Validated tool execution and structured tool errors."""

from collections.abc import Awaitable, Callable, Mapping
import asyncio
from typing import Any

from pydantic import ValidationError

from app.models.tools import validate_tool_arguments
from app.tools.definitions import TOOL_DEFINITIONS
from app.core.config import Settings, get_settings


ToolHandler = Callable[[Any], Awaitable[Mapping[str, Any]]]


class RegistryToolExecutor:
    """Validate tool arguments and dispatch to a registered handler."""

    def __init__(
        self,
        handlers: Mapping[str, ToolHandler] | None = None,
        settings: Settings | None = None,
    ) -> None:
        self.handlers = dict(handlers or {})
        self.settings = settings or get_settings()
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

        for attempt in range(self.settings.tool_max_retries + 1):
            try:
                result = await asyncio.wait_for(
                    handler(validated_arguments),
                    timeout=self.settings.tool_timeout_seconds,
                )
                break
            except (asyncio.TimeoutError, TimeoutError):
                return {
                    "ok": False,
                    "error_type": "tool_timeout",
                    "message": f"The tool {name} timed out before completing.",
                }
            except (ConnectionError, OSError) as error:
                if attempt < self.settings.tool_max_retries:
                    continue
                return {
                    "ok": False,
                    "error_type": "api_error",
                    "message": f"The tool {name} could not reach its external service: {error}",
                }
            except Exception as error:  # noqa: BLE001 - boundary converts tool failures
                return {
                    "ok": False,
                    "error_type": "tool_error",
                    "message": f"The tool {name} failed: {error}",
                }
        else:  # pragma: no cover - loop always returns or breaks
            raise RuntimeError(f"Tool {name} did not produce a result")

        return {"ok": True, "result": dict(result)}
