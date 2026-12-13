"""Tests for tool validation and execution errors."""

import asyncio

import pytest
from app.core.config import Settings
from app.core.cost_tracking import CostTracker, TokenPricing
from app.services.tool_executor import RegistryToolExecutor


@pytest.mark.asyncio
async def test_invalid_tool_arguments_are_returned_as_structured_error():
    tracker = CostTracker(TokenPricing(input_per_million=5, output_per_million=15))
    executor = RegistryToolExecutor(cost_tracker=tracker)

    result = await executor.execute("github_project", {"action": "create_issue"})

    assert result["ok"] is False
    assert result["error_type"] == "invalid_arguments"
    assert tracker.usage.tool_calls == 1
    assert tracker.usage.external_api_calls == 0


@pytest.mark.asyncio
async def test_unknown_tool_is_returned_as_structured_error():
    executor = RegistryToolExecutor()

    result = await executor.execute("not_a_tool", {})

    assert result["ok"] is False
    assert result["error_type"] == "unknown_tool"


@pytest.mark.asyncio
async def test_known_but_unconfigured_tool_is_returned_as_unavailable():
    executor = RegistryToolExecutor()

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "tool_unavailable"


@pytest.mark.asyncio
async def test_timeout_is_returned_as_structured_error():
    async def timed_out_handler(arguments):
        raise TimeoutError("service took too long")

    executor = RegistryToolExecutor({"document_search": timed_out_handler})

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "tool_timeout"


@pytest.mark.asyncio
async def test_connection_failure_is_returned_as_api_error():
    async def failed_handler(arguments):
        raise ConnectionError("service unavailable")

    executor = RegistryToolExecutor({"document_search": failed_handler})

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "api_error"
    assert "service unavailable" not in result["message"]


@pytest.mark.asyncio
async def test_connection_failure_is_retried_once_then_succeeds():
    attempts = 0

    async def flaky_handler(arguments):
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise ConnectionError("temporary failure")
        return {"matches": ["recovered"]}

    executor = RegistryToolExecutor(
        {"document_search": flaky_handler},
        settings=Settings(tool_max_retries=1),
    )

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result == {"ok": True, "result": {"matches": ["recovered"]}}
    assert attempts == 2


@pytest.mark.asyncio
async def test_slow_tool_is_stopped_by_timeout():
    async def slow_handler(arguments):
        await asyncio.sleep(0.05)
        return {"matches": []}

    executor = RegistryToolExecutor(
        {"document_search": slow_handler},
        settings=Settings(tool_timeout_seconds=0.001),
    )

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "tool_timeout"


@pytest.mark.asyncio
async def test_tool_execution_records_usage():
    async def handler(arguments):
        return {"matches": ["result"]}

    tracker = CostTracker(TokenPricing(input_per_million=5, output_per_million=15))
    executor = RegistryToolExecutor({"document_search": handler}, cost_tracker=tracker)

    await executor.execute("document_search", {"query": "architecture"})

    assert tracker.usage.tool_calls == 1
    assert tracker.usage.external_api_calls == 1


@pytest.mark.asyncio
async def test_malformed_handler_result_is_returned_as_tool_error():
    async def malformed_handler(arguments):
        return ["not", "a", "mapping"]

    executor = RegistryToolExecutor({"document_search": malformed_handler})

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "tool_error"
    assert "must return a mapping" not in result["message"]


@pytest.mark.asyncio
async def test_non_serializable_handler_result_is_returned_as_tool_error():
    async def malformed_handler(arguments):
        return {"matches": object()}

    executor = RegistryToolExecutor({"document_search": malformed_handler})

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "tool_error"


@pytest.mark.asyncio
async def test_oversized_handler_result_is_returned_as_tool_error():
    async def oversized_handler(arguments):
        return {"matches": ["x" * 100]}

    executor = RegistryToolExecutor(
        {"document_search": oversized_handler},
        settings=Settings(tool_max_result_chars=100),
    )

    result = await executor.execute("document_search", {"query": "architecture"})

    assert result["ok"] is False
    assert result["error_type"] == "tool_error"
