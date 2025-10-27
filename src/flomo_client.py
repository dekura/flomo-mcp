"""Flomo API 客户端"""

import httpx
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel

from .config import config


class FlomoMemo(BaseModel):
    """Flomo 笔记模型"""
    
    slug: Optional[str] = None
    content: str
    tags: List[str] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    source: Optional[str] = None


class FlomoClient:
    """Flomo API 客户端类"""
    
    def __init__(self, api_key: Optional[str] = None, api_url: Optional[str] = None):
        """
        初始化 Flomo 客户端
        
        Args:
            api_key: Flomo API 密钥，如果不提供则从配置中读取
            api_url: Flomo API URL，如果不提供则从配置中读取
        """
        self.api_key = api_key or config.api_key
        self.api_url = api_url or config.api_url
        self.timeout = config.timeout
        
        if not self.api_key:
            raise ValueError("API key is required")
        
        self.client = httpx.AsyncClient(
            base_url=self.api_url,
            timeout=self.timeout,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
        )
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close()
    
    async def close(self):
        """关闭客户端连接"""
        await self.client.aclose()
    
    async def create_memo(
        self,
        content: str,
        tags: Optional[List[str]] = None,
        source: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        创建新笔记
        
        Args:
            content: 笔记内容
            tags: 标签列表
            source: 来源标识
            
        Returns:
            创建的笔记信息
        """
        payload = {
            "content": content,
        }
        
        if tags:
            # Flomo 使用 #标签 的格式
            tag_str = " ".join([f"#{tag}" for tag in tags])
            payload["content"] = f"{content} {tag_str}"
        
        if source:
            payload["source"] = source
        
        response = await self.client.post("/memo/", json=payload)
        response.raise_for_status()
        return response.json()
    
    async def get_memos(
        self,
        limit: int = 10,
        offset: int = 0,
        tag: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取笔记列表
        
        Args:
            limit: 返回数量限制
            offset: 偏移量
            tag: 按标签筛选
            
        Returns:
            笔记列表
        """
        params = {
            "limit": limit,
            "offset": offset,
        }
        
        if tag:
            params["tag"] = tag
        
        response = await self.client.get("/memo/", params=params)
        response.raise_for_status()
        return response.json()
    
    async def get_memo(self, slug: str) -> Dict[str, Any]:
        """
        获取单个笔记
        
        Args:
            slug: 笔记的唯一标识
            
        Returns:
            笔记详情
        """
        response = await self.client.get(f"/memo/{slug}")
        response.raise_for_status()
        return response.json()
    
    async def update_memo(
        self,
        slug: str,
        content: str,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        更新笔记
        
        Args:
            slug: 笔记的唯一标识
            content: 新的笔记内容
            tags: 新的标签列表
            
        Returns:
            更新后的笔记信息
        """
        payload = {
            "content": content,
        }
        
        if tags:
            tag_str = " ".join([f"#{tag}" for tag in tags])
            payload["content"] = f"{content} {tag_str}"
        
        response = await self.client.put(f"/memo/{slug}", json=payload)
        response.raise_for_status()
        return response.json()
    
    async def delete_memo(self, slug: str) -> Dict[str, Any]:
        """
        删除笔记
        
        Args:
            slug: 笔记的唯一标识
            
        Returns:
            删除结果
        """
        response = await self.client.delete(f"/memo/{slug}")
        response.raise_for_status()
        return response.json()
    
    async def search_memos(
        self,
        query: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        搜索笔记
        
        Args:
            query: 搜索关键词
            limit: 返回数量限制
            
        Returns:
            匹配的笔记列表
        """
        params = {
            "q": query,
            "limit": limit,
        }
        
        response = await self.client.get("/memo/search", params=params)
        response.raise_for_status()
        return response.json()
    
    async def get_tags(self) -> List[str]:
        """
        获取所有标签
        
        Returns:
            标签列表
        """
        response = await self.client.get("/tag/")
        response.raise_for_status()
        data = response.json()
        return [tag["name"] for tag in data] if isinstance(data, list) else []

