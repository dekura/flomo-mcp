"""Flomo MCP Server - 使用 fastMCP 实现"""

from typing import Optional, List
from fastmcp import FastMCP

from .flomo_client import FlomoClient

# 创建 MCP 服务器实例
mcp = FastMCP("Flomo MCP Server")

# 全局 Flomo 客户端实例
_flomo_client: Optional[FlomoClient] = None


async def get_flomo_client() -> FlomoClient:
    """获取或创建 Flomo 客户端实例"""
    global _flomo_client
    if _flomo_client is None:
        _flomo_client = FlomoClient()
    return _flomo_client


def _bounded_int(value: int, minimum: int, maximum: int) -> int:
    """限制 MCP 工具参数范围，避免一次拉取过多数据。"""
    return max(minimum, min(value, maximum))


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
            "result": result,
        }
    except Exception as e:
        return {"success": False, "message": "创建笔记失败", "error": str(e)}


@mcp.tool()
async def list_memos(limit: int = 20) -> dict:
    """
    读取最近的 Flomo 笔记。

    Args:
        limit: 返回笔记数量，默认 20，最多 200
    """
    client = await get_flomo_client()
    safe_limit = _bounded_int(limit, 1, 200)

    try:
        memos = await client.list_memos(limit=safe_limit)
        return {
            "success": True,
            "message": "笔记读取成功",
            "count": len(memos),
            "memos": memos,
        }
    except Exception as e:
        return {
            "success": False,
            "message": "读取笔记失败",
            "error": str(e),
        }


@mcp.tool()
async def search_memos(query: str, limit: int = 20, max_scan: int = 500) -> dict:
    """
    搜索包含关键词的 Flomo 笔记。

    Args:
        query: 搜索关键词
        limit: 返回匹配数量，默认 20，最多 100
        max_scan: 最多扫描最近多少条笔记，默认 500，最多 2000
    """
    client = await get_flomo_client()
    safe_limit = _bounded_int(limit, 1, 100)
    safe_max_scan = _bounded_int(max_scan, safe_limit, 2000)

    try:
        memos = await client.search_memos(
            query=query,
            limit=safe_limit,
            max_scan=safe_max_scan,
        )
        return {
            "success": True,
            "message": "笔记搜索成功",
            "query": query,
            "count": len(memos),
            "memos": memos,
        }
    except Exception as e:
        return {
            "success": False,
            "message": "搜索笔记失败",
            "error": str(e),
        }


@mcp.tool()
async def filter_memos_by_tag(
    tags: List[str],
    match_all: bool = True,
    limit: int = 20,
    max_scan: int = 500,
) -> dict:
    """
    按标签过滤 Flomo 笔记。

    Args:
        tags: 标签列表，可带或不带 # 前缀
        match_all: 是否要求匹配全部标签；为 False 时匹配任一标签
        limit: 返回匹配数量，默认 20，最多 100
        max_scan: 最多扫描最近多少条笔记，默认 500，最多 2000
    """
    client = await get_flomo_client()
    safe_limit = _bounded_int(limit, 1, 100)
    safe_max_scan = _bounded_int(max_scan, safe_limit, 2000)

    try:
        memos = await client.filter_memos_by_tag(
            tags=tags,
            match_all=match_all,
            limit=safe_limit,
            max_scan=safe_max_scan,
        )
        return {
            "success": True,
            "message": "标签过滤成功",
            "tags": tags,
            "match_all": match_all,
            "count": len(memos),
            "memos": memos,
        }
    except Exception as e:
        return {
            "success": False,
            "message": "按标签过滤笔记失败",
            "error": str(e),
        }


@mcp.tool()
async def export_memos_markdown(
    query: Optional[str] = None,
    tags: Optional[List[str]] = None,
    limit: int = 50,
    max_scan: int = 500,
) -> dict:
    """
    将最近笔记、关键词搜索结果或标签过滤结果导出为 Markdown。

    Args:
        query: 可选搜索关键词
        tags: 可选标签列表
        limit: 导出数量，默认 50，最多 200
        max_scan: 搜索或标签过滤时最多扫描最近多少条笔记，默认 500，最多 2000
    """
    client = await get_flomo_client()
    safe_limit = _bounded_int(limit, 1, 200)
    safe_max_scan = _bounded_int(max_scan, safe_limit, 2000)

    try:
        markdown = await client.export_memos_markdown(
            query=query,
            tags=tags,
            limit=safe_limit,
            max_scan=safe_max_scan,
        )
        return {
            "success": True,
            "message": "Markdown 导出成功",
            "markdown": markdown,
        }
    except Exception as e:
        return {
            "success": False,
            "message": "Markdown 导出失败",
            "error": str(e),
        }


def main():
    mcp.run()


if __name__ == "__main__":
    main()
