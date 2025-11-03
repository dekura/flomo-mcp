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


def test_client_requires_api_key():
    """测试客户端需要 API key"""
    with pytest.raises(ValueError, match="API key is required"):
        FlomoClient(api_key="")

