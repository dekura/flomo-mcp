"""Flomo API 客户端"""

import hashlib
import re
import httpx
from html.parser import HTMLParser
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


class _HTMLTextExtractor(HTMLParser):
    """将 Flomo 返回的简单 HTML 内容转换成可读文本。"""

    def __init__(self):
        super().__init__()
        self.parts: List[str] = []

    def handle_starttag(self, tag: str, attrs):
        if tag in {"br", "p", "div", "li"} and self.parts:
            self.parts.append("\n")

    def handle_data(self, data: str):
        if data.strip():
            self.parts.append(data.strip())

    def get_text(self) -> str:
        text = " ".join(part for part in self.parts if part != "\n")
        return re.sub(r"\s+", " ", text).strip()


class FlomoClient:
    """Flomo API 客户端类"""

    read_api_url = "https://flomoapp.com/api/v1/memo/updated/"
    read_salt = "dbbc3dd73364b4084c3a69346e0ce2b2"
    read_page_limit = 200

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_url: Optional[str] = None,
        authorization: Optional[str] = None,
        content_type: Optional[str] = None,
    ):
        """
        初始化 Flomo 客户端

        Args:
            api_key: Flomo API 密钥，如果不提供则从配置中读取
            api_url: Flomo API URL，如果不提供则从配置中读取
            authorization: Flomo Web authorization token，用于读取笔记
            content_type: 写入内容类型，例如 markdown
        """
        self.api_key = config.api_key if api_key is None else api_key
        self.api_url = api_url or config.api_url
        self.authorization = config.authorization if authorization is None else authorization
        self.content_type = config.content_type if content_type is None else content_type
        self.timeout = config.timeout

        self.client = httpx.AsyncClient(
            base_url=self.api_url + "/" + self.api_key,
            timeout=self.timeout,
            headers={
                "Content-Type": "application/json",
            },
            # 禁用代理（如果遇到 SOCKS 代理问题）
            # proxies=None
        )
        self.read_client = httpx.AsyncClient(timeout=self.timeout)

    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close()

    async def close(self):
        """关闭客户端连接"""
        await self.client.aclose()
        await self.read_client.aclose()

    async def create_memo(
        self, content: str, tags: Optional[List[str]] = None, source: Optional[str] = None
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
        if not self.api_key:
            raise ValueError("FLOMO_API_KEY 未设置，请在 .env 文件中配置")

        payload = {
            "content": content,
        }

        if tags:
            # Flomo 使用 #标签 的格式
            tag_str = " ".join([f"#{tag}" for tag in tags])
            payload["content"] = f"{content} {tag_str}"

        if source:
            payload["source"] = source
        if self.content_type:
            payload["content_type"] = self.content_type

        response = await self.client.post("", json=payload)
        response.raise_for_status()
        return response.json()

    def _normalized_authorization(self) -> str:
        """返回带 Bearer 前缀的读取 token。"""
        if not self.authorization:
            raise ValueError("FLOMO_AUTHORIZATION 未设置，请在 .env 文件中配置")

        if self.authorization.startswith("Bearer "):
            return self.authorization
        return f"Bearer {self.authorization}"

    def _read_params(self, pagination: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """生成 Flomo Web 读取接口所需的签名参数。"""
        params: Dict[str, Any] = {
            "limit": self.read_page_limit,
            "tz": "8:0",
            "timestamp": str(int(datetime.now().timestamp())),
            "api_key": "flomo_web",
            "app_version": "5.25.64",
            "platform": "mac",
            "webp": "1",
        }

        if pagination:
            latest_slug = pagination.get("latest_slug", "")
            latest_updated_at = pagination.get("latest_updated_at", 0)
            if latest_slug and latest_updated_at:
                params["latest_slug"] = latest_slug
                params["latest_updated_at"] = latest_updated_at

        param_str = "&".join(f"{key}={value}" for key, value in sorted(params.items()))
        params["sign"] = hashlib.md5((param_str + self.read_salt).encode("utf-8")).hexdigest()
        return params

    async def _read_page(self, pagination: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        response = await self.read_client.get(
            self.read_api_url,
            params=self._read_params(pagination),
            headers={"authorization": self._normalized_authorization()},
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise ValueError(f"flomo read request error: {payload}")
        return payload.get("data", []) or []

    @staticmethod
    def _timestamp_for_pagination(value: Any) -> int:
        if not value:
            return 0
        if isinstance(value, (int, float)):
            return int(value)
        text = str(value).replace("Z", "+00:00")
        try:
            return int(datetime.fromisoformat(text).timestamp())
        except ValueError:
            try:
                return int(datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S").timestamp())
            except ValueError:
                return 0

    @classmethod
    def _datetime_for_sort(cls, value: Any) -> datetime:
        timestamp = cls._timestamp_for_pagination(value)
        if timestamp:
            return datetime.fromtimestamp(timestamp)
        return datetime.min

    @staticmethod
    def _html_to_text(content: str) -> str:
        parser = _HTMLTextExtractor()
        parser.feed(content or "")
        return parser.get_text()

    @staticmethod
    def _extract_inline_tags(content: str) -> List[str]:
        return re.findall(r"(?<!\w)#([\w\u4e00-\u9fff][\w\u4e00-\u9fff/-]*)", content or "")

    def _normalize_memo(self, memo: Dict[str, Any], index: int) -> Dict[str, Any]:
        content = self._html_to_text(memo.get("content", ""))
        tags = memo.get("tags") or self._extract_inline_tags(content)
        slug = memo.get("slug", "")
        return {
            "index": index,
            "slug": slug,
            "content": content,
            "tags": tags,
            "created_at": memo.get("created_at", ""),
            "updated_at": memo.get("updated_at", ""),
            "url": f"https://v.flomoapp.com/mine/?memo_id={slug}" if slug else "",
        }

    async def list_memos(self, limit: int = 20, max_scan: int = 2000) -> List[Dict[str, Any]]:
        """读取最近的 Flomo 笔记。"""
        if limit < 1:
            raise ValueError("limit 必须大于 0")
        if max_scan < limit:
            max_scan = limit

        raw_memos: List[Dict[str, Any]] = []
        pagination: Optional[Dict[str, Any]] = None

        while len(raw_memos) < max_scan:
            page = await self._read_page(pagination)
            raw_memos.extend(page)
            if len(page) < self.read_page_limit:
                break

            last_memo = page[-1]
            pagination = {
                "latest_slug": last_memo.get("slug", ""),
                "latest_updated_at": self._timestamp_for_pagination(last_memo.get("updated_at")),
            }

            if not pagination["latest_slug"] or not pagination["latest_updated_at"]:
                break

        active_memos = [memo for memo in raw_memos[:max_scan] if not memo.get("deleted_at")]
        active_memos = sorted(
            active_memos,
            key=lambda memo: self._datetime_for_sort(memo.get("created_at")),
            reverse=True,
        )
        return [
            self._normalize_memo(memo, index + 1) for index, memo in enumerate(active_memos[:limit])
        ]

    async def search_memos(
        self,
        query: str,
        limit: int = 20,
        max_scan: int = 500,
    ) -> List[Dict[str, Any]]:
        """按关键词搜索 Flomo 笔记。"""
        if not query.strip():
            raise ValueError("query 不能为空")

        memos = await self.list_memos(limit=max_scan, max_scan=max_scan)
        query_lower = query.lower()
        return [memo for memo in memos if query_lower in memo["content"].lower()][:limit]

    async def filter_memos_by_tag(
        self,
        tags: List[str],
        match_all: bool = True,
        limit: int = 20,
        max_scan: int = 500,
    ) -> List[Dict[str, Any]]:
        """按标签过滤 Flomo 笔记。"""
        normalized_tags = {tag.lstrip("#").lower() for tag in tags if tag.strip()}
        if not normalized_tags:
            raise ValueError("tags 不能为空")

        memos = await self.list_memos(limit=max_scan, max_scan=max_scan)
        matched: List[Dict[str, Any]] = []
        for memo in memos:
            memo_tags = {tag.lstrip("#").lower() for tag in memo.get("tags", [])}
            is_match = (
                normalized_tags.issubset(memo_tags)
                if match_all
                else bool(normalized_tags & memo_tags)
            )
            if is_match:
                matched.append(memo)

        return matched[:limit]

    async def export_memos_markdown(
        self,
        query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        limit: int = 50,
        max_scan: int = 500,
    ) -> str:
        """将选中的 Flomo 笔记导出为 Markdown 文本。"""
        if query:
            memos = await self.search_memos(query=query, limit=limit, max_scan=max_scan)
        elif tags:
            memos = await self.filter_memos_by_tag(tags=tags, limit=limit, max_scan=max_scan)
        else:
            memos = await self.list_memos(limit=limit)

        lines = ["# Flomo Memos", ""]
        for memo in memos:
            heading = memo.get("created_at") or memo.get("updated_at") or memo.get("slug") or "Memo"
            lines.extend([f"## {heading}", ""])
            if memo.get("content"):
                lines.extend([memo["content"], ""])
            if memo.get("tags"):
                lines.append(f"**标签**: {', '.join(memo['tags'])}")
            if memo.get("url"):
                lines.append(f"**链接**: {memo['url']}")
            lines.extend(["", "---", ""])

        return "\n".join(lines).strip()
