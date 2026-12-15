"""Safe local handlers available during development."""

import subprocess
from pathlib import Path
from typing import Any
from uuid import uuid4


def build_default_handlers(project_root: Path | None = None) -> dict[str, Any]:
    root = project_root or Path(__file__).resolve().parents[2]
    tasks: dict[str, dict[str, Any]] = {}

    async def document_search(arguments: dict[str, Any]) -> dict[str, Any]:
        query = arguments["query"].strip().lower()
        scope = arguments.get("document_scope", "project")
        base = root / ("docs" if scope == "knowledge_base" else "")
        files = [path for path in base.rglob("*.md") if path.is_file()] if base.exists() else []
        matches = []
        for path in files:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if query in text.lower():
                matches.append({"document": str(path.relative_to(root)), "excerpt": _excerpt(text, query)})
        return {"query": arguments["query"], "matches": matches[: arguments.get("max_results", 5)]}

    async def task_management(arguments: dict[str, Any]) -> dict[str, Any]:
        action = arguments["action"]
        if action == "create":
            task_id = f"task-{uuid4().hex[:8]}"
            tasks[task_id] = {
                "id": task_id,
                "title": arguments["title"],
                "due_date": arguments.get("due_date"),
                "completed": False,
            }
            return {"task": tasks[task_id]}
        if action == "list":
            return {"tasks": list(tasks.values())}
        task_id = arguments.get("task_id")
        if task_id not in tasks:
            return {"ok": False, "message": "Task not found."}
        tasks[task_id]["completed"] = True
        return {"task": tasks[task_id]}

    async def github_project(arguments: dict[str, Any]) -> dict[str, Any]:
        if arguments["action"] != "repository_status":
            return {"ok": False, "message": "Only repository_status is available locally."}
        def git(*args: str) -> str:
            return subprocess.run(
                ["git", *args], cwd=root, check=True, capture_output=True, text=True
            ).stdout.strip()
        return {
            "branch": git("branch", "--show-current"),
            "latest_commit": git("log", "-1", "--pretty=%h %s"),
            "working_tree": "clean" if not git("status", "--porcelain") else "dirty",
        }

    return {
        "document_search": document_search,
        "github_project": github_project,
        "task_management": task_management,
    }


def _excerpt(text: str, query: str, radius: int = 180) -> str:
    index = text.lower().find(query)
    start = max(0, index - radius)
    return " ".join(text[start : index + len(query) + radius].split())
