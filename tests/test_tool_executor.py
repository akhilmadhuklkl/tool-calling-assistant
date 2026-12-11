"""Tests for tool validation and execution errors."""

import pytest

from app.services.tool_executor import RegistryToolExecutor


@pytest.mark.asyncio
async def test_invalid_tool_arguments_are_returned_as_structured_error():
    executor = RegistryToolExecutor()

    result = await executor.execute("github_project", {"action": "create_issue"})

    assert result["ok"] is False
    assert result["error_type"] == "invalid_arguments"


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
