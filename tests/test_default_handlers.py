import pytest
from app.tools.default_handlers import build_default_handlers


@pytest.mark.asyncio
async def test_document_search_returns_matching_project_document(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "guide.md").write_text("Gemini tool calling guide", encoding="utf-8")

    result = await build_default_handlers(tmp_path)["document_search"]({"query": "Gemini"})

    assert result["matches"][0]["document"] == "docs/guide.md"
    assert "Gemini" in result["matches"][0]["excerpt"]
