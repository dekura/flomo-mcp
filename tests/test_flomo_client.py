"""Flomo Client 测试"""

import hashlib

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.flomo_client import FlomoClient


@pytest.fixture
def mock_httpx_client():
    """模拟 httpx 客户端"""
    with patch("src.flomo_client.httpx.AsyncClient") as mock:
        client = MagicMock()
        mock.return_value = client
        yield client


@pytest.mark.asyncio
async def test_create_memo(mock_httpx_client):
    """测试创建笔记"""
    # 设置模拟响应
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "slug": "test-123",
        "content": "测试笔记",
        "created_at": "2024-01-01T00:00:00Z",
    }
    mock_httpx_client.post = AsyncMock(return_value=mock_response)

    # 创建客户端并测试
    client = FlomoClient(api_key="test_key")
    result = await client.create_memo(content="测试笔记", tags=["测试"])

    assert result["slug"] == "test-123"
    assert result["content"] == "测试笔记"
    mock_httpx_client.post.assert_called_once()


@pytest.mark.asyncio
async def test_create_memo_includes_content_type(mock_httpx_client):
    """测试创建 Markdown 笔记时带上 content_type"""
    mock_response = MagicMock()
    mock_response.json.return_value = {"slug": "test-123", "content": "测试笔记"}
    mock_httpx_client.post = AsyncMock(return_value=mock_response)

    client = FlomoClient(api_key="test_key", content_type="markdown")
    await client.create_memo(content="**测试笔记**")

    _, kwargs = mock_httpx_client.post.call_args
    assert kwargs["json"]["content_type"] == "markdown"


@pytest.mark.asyncio
async def test_list_memos_sends_signed_read_request(mock_httpx_client):
    """测试读取笔记时带上签名参数和 authorization header"""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": "memo-1",
                "content": "<p>测试 #标签</p>",
                "tags": ["标签"],
                "created_at": "2024-01-01T00:00:00+08:00",
                "updated_at": "2024-01-01T00:00:00+08:00",
            }
        ],
    }
    mock_httpx_client.get = AsyncMock(return_value=mock_response)

    client = FlomoClient(api_key="", authorization="token")
    result = await client.list_memos(limit=1)

    assert result[0]["slug"] == "memo-1"
    assert result[0]["content"] == "测试 #标签"
    assert result[0]["url"].endswith("memo_id=memo-1")
    _, kwargs = mock_httpx_client.get.call_args
    assert kwargs["headers"]["authorization"] == "Bearer token"
    assert kwargs["params"]["api_key"] == "flomo_web"
    params_without_sign = {key: value for key, value in kwargs["params"].items() if key != "sign"}
    param_str = "&".join(f"{key}={value}" for key, value in sorted(params_without_sign.items()))
    expected_sign = hashlib.md5((param_str + FlomoClient.read_salt).encode("utf-8")).hexdigest()
    assert kwargs["params"]["sign"] == expected_sign


@pytest.mark.asyncio
async def test_list_memos_skips_deleted_memos(mock_httpx_client):
    """测试读取笔记时跳过 Flomo 删除后保留在 updated feed 中的 tombstone"""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": "deleted-memo",
                "content": "<p>已删除内容</p>",
                "tags": [],
                "created_at": "2026-05-18 22:50:14",
                "updated_at": "2026-05-18 22:57:06",
                "deleted_at": "2026-05-18 22:57:06",
            },
            {
                "slug": "active-memo",
                "content": "<p>保留内容</p>",
                "tags": [],
                "created_at": "2026-05-18 22:56:59",
                "updated_at": "2026-05-18 22:56:59",
                "deleted_at": None,
            },
        ],
    }
    mock_httpx_client.get = AsyncMock(return_value=mock_response)

    client = FlomoClient(api_key="", authorization="Bearer token")
    result = await client.list_memos(limit=10)

    assert [memo["slug"] for memo in result] == ["active-memo"]


@pytest.mark.asyncio
async def test_list_memos_requires_authorization(mock_httpx_client):
    """测试读取笔记需要 FLOMO_AUTHORIZATION"""
    client = FlomoClient(api_key="", authorization="")

    with pytest.raises(ValueError, match="FLOMO_AUTHORIZATION"):
        await client.list_memos(limit=1)


@pytest.mark.asyncio
async def test_list_memos_paginates_until_limit(mock_httpx_client):
    """测试读取笔记会按 latest_slug 翻页直到满足 limit"""
    first_response = MagicMock()
    first_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": f"memo-{i}",
                "content": f"<p>内容 {i}</p>",
                "tags": [],
                "created_at": "2024-01-01T00:00:00+08:00",
                "updated_at": "2024-01-01T00:00:00+08:00",
            }
            for i in range(200)
        ],
    }
    second_response = MagicMock()
    second_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": "memo-200",
                "content": "<p>内容 200</p>",
                "tags": [],
                "created_at": "2024-01-02T00:00:00+08:00",
                "updated_at": "2024-01-02T00:00:00+08:00",
            }
        ],
    }
    mock_httpx_client.get = AsyncMock(side_effect=[first_response, second_response])

    client = FlomoClient(api_key="", authorization="Bearer token")
    result = await client.list_memos(limit=201)

    assert len(result) == 201
    assert mock_httpx_client.get.call_count == 2
    _, second_kwargs = mock_httpx_client.get.call_args
    assert second_kwargs["params"]["latest_slug"] == "memo-199"


@pytest.mark.asyncio
async def test_list_memos_returns_newest_created_memos_across_pages(mock_httpx_client):
    """测试最近笔记会跨页扫描后按创建时间倒序返回"""
    first_response = MagicMock()
    first_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": f"old-{i}",
                "content": f"<p>旧内容 {i}</p>",
                "tags": [],
                "created_at": "2021-01-01 00:00:00",
                "updated_at": "2021-01-01 00:00:00",
            }
            for i in range(200)
        ],
    }
    second_response = MagicMock()
    second_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": "newest",
                "content": "<p>最新内容</p>",
                "tags": [],
                "created_at": "2026-05-03 20:53:57",
                "updated_at": "2026-05-03 20:53:57",
            }
        ],
    }
    mock_httpx_client.get = AsyncMock(side_effect=[first_response, second_response])

    client = FlomoClient(api_key="", authorization="Bearer token")
    result = await client.list_memos(limit=1)

    assert [memo["slug"] for memo in result] == ["newest"]
    assert mock_httpx_client.get.call_count == 2


@pytest.mark.asyncio
async def test_search_and_tag_filter_use_normalized_memo_text(mock_httpx_client):
    """测试搜索和标签过滤基于规范化后的笔记内容"""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": "memo-1",
                "content": "<p>Knowledge Management #PKM</p>",
                "tags": ["PKM"],
                "created_at": "2024-01-01T00:00:00+08:00",
                "updated_at": "2024-01-01T00:00:00+08:00",
            },
            {
                "slug": "memo-2",
                "content": "<p>读书笔记 #Reading</p>",
                "tags": ["Reading"],
                "created_at": "2024-01-02T00:00:00+08:00",
                "updated_at": "2024-01-02T00:00:00+08:00",
            },
        ],
    }
    mock_httpx_client.get = AsyncMock(return_value=mock_response)

    client = FlomoClient(api_key="", authorization="Bearer token")

    search_result = await client.search_memos("knowledge", limit=5, max_scan=5)
    tag_result = await client.filter_memos_by_tag(["reading"], limit=5, max_scan=5)

    assert [memo["slug"] for memo in search_result] == ["memo-1"]
    assert [memo["slug"] for memo in tag_result] == ["memo-2"]


@pytest.mark.asyncio
async def test_export_memos_markdown_formats_selected_memos(mock_httpx_client):
    """测试 Markdown 导出包含时间、标签、链接和内容"""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "code": 0,
        "data": [
            {
                "slug": "memo-1",
                "content": "<p>整理材料 #Inbox</p>",
                "tags": ["Inbox"],
                "created_at": "2024-01-01T00:00:00+08:00",
                "updated_at": "2024-01-01T00:00:00+08:00",
            }
        ],
    }
    mock_httpx_client.get = AsyncMock(return_value=mock_response)

    client = FlomoClient(api_key="", authorization="Bearer token")
    markdown = await client.export_memos_markdown(tags=["inbox"], limit=5, max_scan=5)

    assert "# Flomo Memos" in markdown
    assert "整理材料 #Inbox" in markdown
    assert "**标签**: Inbox" in markdown
    assert "memo_id=memo-1" in markdown


@pytest.mark.asyncio
async def test_create_memo_requires_api_key():
    """测试写入笔记需要 API key"""
    client = FlomoClient(api_key="")

    with pytest.raises(ValueError, match="FLOMO_API_KEY"):
        await client.create_memo(content="测试笔记")
