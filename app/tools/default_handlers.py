"""Safe local handlers available during development."""

from pathlib import Path
from typing import Any


def build_default_handlers(project_root: Path | None = None) -> dict[str, Any]:
    root = project_root or Path(__file__).resolve().parents[2]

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

    return {"document_search": document_search}


def _excerpt(text: str, query: str, radius: int = 180) -> str:
    index = text.lower().find(query)
    start = max(0, index - radius)
    return " ".join(text[start : index + len(query) + radius].split())
