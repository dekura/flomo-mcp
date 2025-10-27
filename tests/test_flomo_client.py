"""Flomo Client 测试"""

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
        "created_at": "2024-01-01T00:00:00Z"
    }
    mock_httpx_client.post = AsyncMock(return_value=mock_response)
    
    # 创建客户端并测试
    client = FlomoClient(api_key="test_key")
    result = await client.create_memo(content="测试笔记", tags=["测试"])
    
    assert result["slug"] == "test-123"
    assert result["content"] == "测试笔记"
    mock_httpx_client.post.assert_called_once()


@pytest.mark.asyncio
async def test_get_memos(mock_httpx_client):
    """测试获取笔记列表"""
    # 设置模拟响应
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {"slug": "memo-1", "content": "笔记1"},
        {"slug": "memo-2", "content": "笔记2"}
    ]
    mock_httpx_client.get = AsyncMock(return_value=mock_response)
    
    # 创建客户端并测试
    client = FlomoClient(api_key="test_key")
    result = await client.get_memos(limit=10)
    
    assert len(result) == 2
    assert result[0]["slug"] == "memo-1"
    mock_httpx_client.get.assert_called_once()


@pytest.mark.asyncio
async def test_search_memos(mock_httpx_client):
    """测试搜索笔记"""
    # 设置模拟响应
    mock_response = MagicMock()
    mock_response.json.return_value = [
        {"slug": "memo-1", "content": "包含关键词的笔记"}
    ]
    mock_httpx_client.get = AsyncMock(return_value=mock_response)
    
    # 创建客户端并测试
    client = FlomoClient(api_key="test_key")
    result = await client.search_memos(query="关键词", limit=10)
    
    assert len(result) == 1
    assert "关键词" in result[0]["content"]
    mock_httpx_client.get.assert_called_once()


@pytest.mark.asyncio
async def test_delete_memo(mock_httpx_client):
    """测试删除笔记"""
    # 设置模拟响应
    mock_response = MagicMock()
    mock_response.json.return_value = {"success": True}
    mock_httpx_client.delete = AsyncMock(return_value=mock_response)
    
    # 创建客户端并测试
    client = FlomoClient(api_key="test_key")
    result = await client.delete_memo(slug="test-123")
    
    assert result["success"] is True
    mock_httpx_client.delete.assert_called_once()


def test_client_requires_api_key():
    """测试客户端需要 API key"""
    with pytest.raises(ValueError, match="API key is required"):
        FlomoClient(api_key="")

