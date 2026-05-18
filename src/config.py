"""配置管理模块"""

import os
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class FlomoConfig(BaseModel):
    """Flomo API 配置"""

    api_url: str = Field(
        default_factory=lambda: os.getenv("FLOMO_API_URL", "https://flomoapp.com/api"),
        description="Flomo API 基础URL",
    )
    api_key: str = Field(
        default_factory=lambda: os.getenv("FLOMO_API_KEY", ""), description="Flomo API 密钥"
    )
    authorization: str = Field(
        default_factory=lambda: os.getenv("FLOMO_AUTHORIZATION", ""),
        description="Flomo Web 端 authorization token，用于读取笔记",
    )
    content_type: str = Field(
        default_factory=lambda: os.getenv("FLOMO_CONTENT_TYPE", ""),
        description="Flomo 写入内容类型，例如 markdown",
    )
    timeout: int = Field(
        default_factory=lambda: int(os.getenv("FLOMO_TIMEOUT", "30")),
        description="API 请求超时时间（秒）",
    )

    def validate_write_config(self) -> bool:
        """验证写入配置是否完整"""
        if not self.api_key:
            raise ValueError("FLOMO_API_KEY 未设置，请在 .env 文件中配置")
        return True

    def validate_read_config(self) -> bool:
        """验证读取配置是否完整"""
        if not self.authorization:
            raise ValueError("FLOMO_AUTHORIZATION 未设置，请在 .env 文件中配置")
        return True

    def validate_config(self) -> bool:
        """兼容旧调用：默认验证写入配置"""
        return self.validate_write_config()


# 全局配置实例
config = FlomoConfig()
