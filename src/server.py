"""Flomo MCP Server - 使用 fastMCP 实现"""

from typing import Optional, List
from fastmcp import FastMCP

from .flomo_client import FlomoClient
from .config import config

# 创建 MCP 服务器实例
mcp = FastMCP("Flomo MCP Server")

# 全局 Flomo 客户端实例
_flomo_client: Optional[FlomoClient] = None


async def get_flomo_client() -> FlomoClient:
    """获取或创建 Flomo 客户端实例"""
    global _flomo_client
    if _flomo_client is None:
        config.validate_config()
        _flomo_client = FlomoClient()
    return _flomo_client


@mcp.tool()
async def create_memo(content: str, tags: Optional[List[str]] = None) -> dict:
    """
    创建一条新的 Flomo 笔记

    Args:
        content: 笔记内容
        tags: 标签列表（可选），例如 ["工作", "想法"]

    Returns:
        创建结果的字典，包含状态和详细信息
    """
    client = await get_flomo_client()

    try:
        result = await client.create_memo(content=content, tags=tags, source="mcp-server")
        return {
            "success": True,
            "message": "笔记创建成功",
            "content": content,
            "tags": tags or [],
            "result": result
        }
    except Exception as e:
        return {
            "success": False,
            "message": "创建笔记失败",
            "error": str(e)
        }

def main():
    mcp.run()

if __name__ == "__main__":
    main()

