"""配置管理模块"""

import os
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class FlomoConfig(BaseModel):
    """Flomo API 配置"""
    
    api_url: str = Field(
        default_factory=lambda: os.getenv("FLOMO_API_URL", "https://flomoapp.com/api"),
        description="Flomo API 基础URL"
    )
    api_key: str = Field(
        default_factory=lambda: os.getenv("FLOMO_API_KEY", ""),
        description="Flomo API 密钥"
    )
    timeout: int = Field(
        default_factory=lambda: int(os.getenv("FLOMO_TIMEOUT", "30")),
        description="API 请求超时时间（秒）"
    )
    
    def validate_config(self) -> bool:
        """验证配置是否完整"""
        if not self.api_key:
            raise ValueError("FLOMO_API_KEY 未设置，请在 .env 文件中配置")
        return True


# 全局配置实例
config = FlomoConfig()

