#!/usr/bin/env python
"""Flomo MCP Server 启动脚本"""

import sys
import asyncio
from src.server import mcp

if __name__ == "__main__":
    try:
        print("🚀 启动 Flomo MCP Server...")
        print("📝 服务器正在运行，等待连接...")
        mcp.run()
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

