import pytest
from app.tools.default_handlers import build_default_handlers


@pytest.mark.asyncio
async def test_document_search_returns_matching_project_document():
    result = await build_default_handlers()["document_search"]({"query": "Gemini"})

    assert result["matches"]
    assert result["matches"][0]["document"].endswith(".md")
    assert "Gemini" in result["matches"][0]["excerpt"]


@pytest.mark.asyncio
async def test_task_management_creates_lists_and_completes_task():
    handler = build_default_handlers()["task_management"]

    created = await handler({"action": "create", "title": "Review the tool loop"})
    task = created["task"]
    assert task["completed"] is False

    listed = await handler({"action": "list"})
    assert listed["tasks"] == [task]

    completed = await handler({"action": "complete", "task_id": task["id"]})
    assert completed["task"]["completed"] is True


@pytest.mark.asyncio
async def test_repository_status_is_read_only():
    result = await build_default_handlers()["github_project"]({"action": "repository_status"})

    assert result["branch"]
    assert result["latest_commit"]
    assert result["working_tree"] in {"clean", "dirty"}
