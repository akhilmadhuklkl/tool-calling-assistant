import pytest
from app.tools.default_handlers import build_default_handlers


@pytest.mark.asyncio
async def test_document_search_returns_matching_project_document():
    result = await build_default_handlers()["document_search"]({"query": "Gemini"})

    assert result["matches"]
    assert result["matches"][0]["document"].endswith(".md")
    assert "Gemini" in result["matches"][0]["excerpt"]
