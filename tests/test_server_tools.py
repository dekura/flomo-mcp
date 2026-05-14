"""Flomo MCP 工具测试"""

import pytest

from src import server


class FakeFlomoClient:
    async def list_memos(self, limit: int):
        return [{"slug": "memo-1", "content": "测试", "tags": ["Inbox"]}][:limit]

    async def search_memos(self, query: str, limit: int, max_scan: int):
        return [{"slug": "memo-1", "content": query, "tags": []}][:limit]

    async def filter_memos_by_tag(self, tags, match_all: bool, limit: int, max_scan: int):
        return [{"slug": "memo-1", "content": "测试", "tags": tags}][:limit]

    async def export_memos_markdown(self, query, tags, limit: int, max_scan: int):
        return "# Flomo Memos\n\n测试"


@pytest.fixture
def fake_client(monkeypatch):
    async def get_client():
        return FakeFlomoClient()

    monkeypatch.setattr(server, "get_flomo_client", get_client)


@pytest.mark.asyncio
async def test_list_memos_tool_returns_count_and_memos(fake_client):
    result = await server.list_memos(limit=10)

    assert result["success"] is True
    assert result["count"] == 1
    assert result["memos"][0]["slug"] == "memo-1"


@pytest.mark.asyncio
async def test_search_memos_tool_returns_query_matches(fake_client):
    result = await server.search_memos(query="PKM", limit=10, max_scan=100)

    assert result["success"] is True
    assert result["count"] == 1
    assert result["memos"][0]["content"] == "PKM"


@pytest.mark.asyncio
async def test_filter_memos_by_tag_tool_returns_tag_matches(fake_client):
    result = await server.filter_memos_by_tag(tags=["Inbox"], limit=10, max_scan=100)

    assert result["success"] is True
    assert result["count"] == 1
    assert result["memos"][0]["tags"] == ["Inbox"]


@pytest.mark.asyncio
async def test_export_memos_markdown_tool_returns_markdown(fake_client):
    result = await server.export_memos_markdown(tags=["Inbox"], limit=10, max_scan=100)

    assert result["success"] is True
    assert result["markdown"].startswith("# Flomo Memos")
