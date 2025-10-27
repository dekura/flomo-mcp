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
async def create_memo(content: str, tags: Optional[List[str]] = None) -> str:
    """
    创建一条新的 Flomo 笔记
    
    Args:
        content: 笔记内容
        tags: 标签列表（可选），例如 ["工作", "想法"]
        
    Returns:
        创建成功的消息和笔记信息
    """
    client = await get_flomo_client()
    
    try:
        result = await client.create_memo(content=content, tags=tags, source="mcp-server")
        return f"✅ 笔记创建成功！\n\n内容: {content}\n标签: {', '.join(tags) if tags else '无'}\n\n详情: {result}"
    except Exception as e:
        return f"❌ 创建笔记失败: {str(e)}"


@mcp.tool()
async def get_recent_memos(limit: int = 10, tag: Optional[str] = None) -> str:
    """
    获取最近的 Flomo 笔记列表
    
    Args:
        limit: 返回的笔记数量，默认 10 条
        tag: 按标签筛选（可选）
        
    Returns:
        笔记列表的格式化文本
    """
    client = await get_flomo_client()
    
    try:
        memos = await client.get_memos(limit=limit, tag=tag)
        
        if not memos:
            return "📭 没有找到笔记"
        
        result = f"📝 最近的 {len(memos)} 条笔记"
        if tag:
            result += f"（标签: #{tag}）"
        result += ":\n\n"
        
        for i, memo in enumerate(memos, 1):
            content = memo.get("content", "")
            created = memo.get("created_at", "")
            slug = memo.get("slug", "")
            result += f"{i}. [{slug}] {content[:100]}{'...' if len(content) > 100 else ''}\n"
            result += f"   创建时间: {created}\n\n"
        
        return result
    except Exception as e:
        return f"❌ 获取笔记失败: {str(e)}"


@mcp.tool()
async def get_memo_detail(slug: str) -> str:
    """
    获取指定笔记的详细信息
    
    Args:
        slug: 笔记的唯一标识符
        
    Returns:
        笔记的详细信息
    """
    client = await get_flomo_client()
    
    try:
        memo = await client.get_memo(slug=slug)
        
        content = memo.get("content", "")
        created = memo.get("created_at", "")
        updated = memo.get("updated_at", "")
        
        result = f"📄 笔记详情 [{slug}]\n\n"
        result += f"内容:\n{content}\n\n"
        result += f"创建时间: {created}\n"
        result += f"更新时间: {updated}\n"
        
        return result
    except Exception as e:
        return f"❌ 获取笔记详情失败: {str(e)}"


@mcp.tool()
async def update_memo(slug: str, content: str, tags: Optional[List[str]] = None) -> str:
    """
    更新指定的 Flomo 笔记
    
    Args:
        slug: 笔记的唯一标识符
        content: 新的笔记内容
        tags: 新的标签列表（可选）
        
    Returns:
        更新结果消息
    """
    client = await get_flomo_client()
    
    try:
        result = await client.update_memo(slug=slug, content=content, tags=tags)
        return f"✅ 笔记更新成功！\n\n新内容: {content}\n标签: {', '.join(tags) if tags else '无'}\n\n详情: {result}"
    except Exception as e:
        return f"❌ 更新笔记失败: {str(e)}"


@mcp.tool()
async def delete_memo(slug: str) -> str:
    """
    删除指定的 Flomo 笔记
    
    Args:
        slug: 笔记的唯一标识符
        
    Returns:
        删除结果消息
    """
    client = await get_flomo_client()
    
    try:
        await client.delete_memo(slug=slug)
        return f"✅ 笔记 [{slug}] 已成功删除"
    except Exception as e:
        return f"❌ 删除笔记失败: {str(e)}"


@mcp.tool()
async def search_memos(query: str, limit: int = 10) -> str:
    """
    搜索 Flomo 笔记
    
    Args:
        query: 搜索关键词
        limit: 返回的笔记数量，默认 10 条
        
    Returns:
        搜索结果的格式化文本
    """
    client = await get_flomo_client()
    
    try:
        memos = await client.search_memos(query=query, limit=limit)
        
        if not memos:
            return f"🔍 没有找到包含 '{query}' 的笔记"
        
        result = f"🔍 找到 {len(memos)} 条包含 '{query}' 的笔记:\n\n"
        
        for i, memo in enumerate(memos, 1):
            content = memo.get("content", "")
            slug = memo.get("slug", "")
            result += f"{i}. [{slug}] {content[:100]}{'...' if len(content) > 100 else ''}\n\n"
        
        return result
    except Exception as e:
        return f"❌ 搜索笔记失败: {str(e)}"


@mcp.tool()
async def get_all_tags() -> str:
    """
    获取所有 Flomo 标签
    
    Returns:
        所有标签的列表
    """
    client = await get_flomo_client()
    
    try:
        tags = await client.get_tags()
        
        if not tags:
            return "🏷️ 暂无标签"
        
        result = f"🏷️ 共有 {len(tags)} 个标签:\n\n"
        result += ", ".join([f"#{tag}" for tag in tags])
        
        return result
    except Exception as e:
        return f"❌ 获取标签失败: {str(e)}"


# 资源：提供 Flomo 笔记作为资源
@mcp.resource("flomo://memos/recent")
async def get_recent_memos_resource() -> str:
    """获取最近的笔记作为资源"""
    return await get_recent_memos(limit=20)


@mcp.resource("flomo://tags")
async def get_tags_resource() -> str:
    """获取所有标签作为资源"""
    return await get_all_tags()


# 提示词：为常见操作提供提示
@mcp.prompt()
async def quick_note_prompt(topic: str) -> str:
    """
    快速记笔记的提示词模板
    
    Args:
        topic: 笔记主题
    """
    return f"""请帮我创建一条关于 "{topic}" 的 Flomo 笔记。

笔记应该：
1. 简洁明了，突出重点
2. 包含相关的标签
3. 便于日后检索

请使用 create_memo 工具来创建这条笔记。"""


@mcp.prompt()
async def organize_notes_prompt(tag: str) -> str:
    """
    整理笔记的提示词模板
    
    Args:
        tag: 要整理的标签
    """
    return f"""请帮我整理标签为 "#{tag}" 的 Flomo 笔记。

步骤：
1. 使用 get_recent_memos 获取该标签下的所有笔记
2. 分析笔记内容，找出重复或相关的主题
3. 提供整理建议

请开始整理。"""


if __name__ == "__main__":
    # 运行 MCP 服务器
    mcp.run()

