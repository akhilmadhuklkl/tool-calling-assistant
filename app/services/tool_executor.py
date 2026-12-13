"""Validated tool execution and structured tool errors."""

import asyncio
import json
import time
from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.core.cost_tracking import CostTracker, UsageRecord
from app.core.logging_config import get_logger
from app.models.tools import validate_tool_arguments
from app.tools.definitions import TOOL_DEFINITIONS

ToolHandler = Callable[[Any], Awaitable[Mapping[str, Any]]]
logger = get_logger(__name__)


class RegistryToolExecutor:
    """Validate tool arguments and dispatch to a registered handler."""

    def __init__(
        self,
        handlers: Mapping[str, ToolHandler] | None = None,
        settings: Settings | None = None,
        cost_tracker: CostTracker | None = None,
    ) -> None:
        self.handlers = dict(handlers or {})
        self.settings = settings or get_settings()
        self.cost_tracker = cost_tracker
        self.known_tools = {
            definition["function"]["name"] for definition in TOOL_DEFINITIONS
        }

    async def execute(
        self,
        name: str,
        arguments: Mapping[str, Any],
    ) -> Mapping[str, Any]:
        """Return a success or error result suitable for the model."""

        if self.cost_tracker is not None:
            self.cost_tracker.record(UsageRecord(tool_calls=1))
        started_at = time.perf_counter()
        try:
            validated_arguments = validate_tool_arguments(name, dict(arguments))
            logger.info("tool_arguments_validated", tool=name)
        except ValidationError as error:
            logger.warning("tool_arguments_invalid", tool=name)
            return {
                "ok": False,
                "error_type": "invalid_arguments",
                "message": f"Invalid arguments for {name}: {error}",
            }
        except ValueError as error:
            logger.warning("tool_unknown", tool=name)
            return {
                "ok": False,
                "error_type": "unknown_tool",
                "message": str(error),
            }

        handler = self.handlers.get(name)
        if handler is None:
            logger.warning("tool_unavailable", tool=name)
            return {
                "ok": False,
                "error_type": "tool_unavailable" if name in self.known_tools else "unknown_tool",
                "message": (
                    f"The tool {name} is currently unavailable."
                    if name in self.known_tools
                    else f"The tool {name} is not registered."
                ),
            }

        if self.cost_tracker is not None:
            self.cost_tracker.record(UsageRecord(external_api_calls=1))

        for attempt in range(self.settings.tool_max_retries + 1):
            try:
                result = await asyncio.wait_for(
                    handler(validated_arguments),
                    timeout=self.settings.tool_timeout_seconds,
                )
                if not isinstance(result, Mapping):
                    raise TypeError("Tool handlers must return a mapping")
                serialized_result = json.dumps(result)
                if len(serialized_result) > self.settings.tool_max_result_chars:
                    raise ValueError("Tool result exceeds the configured size limit")
                logger.info(
                    "tool_succeeded",
                    tool=name,
                    attempt=attempt + 1,
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                )
                break
            except TimeoutError:
                logger.warning(
                    "tool_timed_out",
                    tool=name,
                    attempt=attempt + 1,
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                )
                return {
                    "ok": False,
                    "error_type": "tool_timeout",
                    "message": f"The tool {name} timed out before completing.",
                }
            except (ConnectionError, OSError) as error:
                logger.warning(
                    "tool_api_error",
                    tool=name,
                    attempt=attempt + 1,
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                    error=str(error),
                )
                if attempt < self.settings.tool_max_retries:
                    continue
                return {
                    "ok": False,
                    "error_type": "api_error",
                    "message": f"The tool {name} could not reach its external service.",
                }
            except Exception:  # noqa: BLE001 - boundary converts tool failures
                logger.exception(
                    "tool_failed",
                    tool=name,
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                )
                return {
                    "ok": False,
                    "error_type": "tool_error",
                    "message": f"The tool {name} failed while processing the request.",
                }
        else:  # pragma: no cover - loop always returns or breaks
            raise RuntimeError(f"Tool {name} did not produce a result")

        return {"ok": True, "result": dict(result)}
