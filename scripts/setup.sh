#!/bin/bash
# Flomo MCP Server 快速设置脚本

set -e

echo "🚀 Flomo MCP Server 快速设置"
echo "================================"

# 检查 uv 是否安装
if ! command -v uv &> /dev/null; then
    echo "❌ uv 未安装"
    echo "正在安装 uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo "✅ uv 安装完成"
else
    echo "✅ uv 已安装: $(uv --version)"
fi

# 同步依赖
echo ""
echo "📦 安装依赖..."
uv sync

# 检查 .env 文件
if [ ! -f .env ]; then
    echo ""
    echo "⚠️  .env 文件不存在"
    echo "正在从 .env.example 创建..."
    cp .env.example .env
    echo "✅ .env 文件已创建"
    echo ""
    echo "⚠️  请编辑 .env 文件并填入你的 FLOMO_API_KEY"
    echo "   编辑命令: nano .env 或 vim .env"
else
    echo "✅ .env 文件已存在"
fi

echo ""
echo "================================"
echo "✅ 设置完成！"
echo ""
echo "下一步："
echo "  1. 编辑 .env 文件，填入你的 FLOMO_API_KEY"
echo "  2. 运行服务器: uv run flomo-mcp"
echo "  3. 或查看帮助: make help"
echo ""

