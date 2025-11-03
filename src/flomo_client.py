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
            base_url=self.api_url + "/" + self.api_key,
            timeout=self.timeout,
            headers={
                "Content-Type": "application/json",
            },
            # 禁用代理（如果遇到 SOCKS 代理问题）
            # proxies=None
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
        
        response = await self.client.post("", json=payload)
        response.raise_for_status()
        return response.json()

