#!/bin/bash
# Flomo MCP Server 安装验证脚本

set -e

echo "🔍 Flomo MCP Server 安装验证"
echo "================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查函数
check_command() {
    if command -v $1 &> /dev/null; then
        echo -e "${GREEN}✅ $1 已安装${NC}"
        if [ ! -z "$2" ]; then
            echo "   版本: $($1 $2 2>&1 | head -n 1)"
        fi
        return 0
    else
        echo -e "${RED}❌ $1 未安装${NC}"
        return 1
    fi
}

# 检查文件
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✅ $1 存在${NC}"
        return 0
    else
        echo -e "${RED}❌ $1 不存在${NC}"
        return 1
    fi
}

# 检查目录
check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✅ $1 目录存在${NC}"
        return 0
    else
        echo -e "${RED}❌ $1 目录不存在${NC}"
        return 1
    fi
}

# 1. 检查必需的命令
echo "📦 检查必需的工具..."
check_command "python3" "--version"
check_command "uv" "--version"
echo ""

# 2. 检查项目结构
echo "📁 检查项目结构..."
check_dir "src"
check_dir "tests"
check_dir "scripts"
check_file "pyproject.toml"
check_file "uv.lock"
check_file ".python-version"
echo ""

# 3. 检查源代码文件
echo "📝 检查源代码文件..."
check_file "src/__init__.py"
check_file "src/config.py"
check_file "src/flomo_client.py"
check_file "src/server.py"
echo ""

# 4. 检查配置文件
echo "⚙️  检查配置文件..."
check_file ".env.example"
if [ -f ".env" ]; then
    echo -e "${GREEN}✅ .env 文件存在${NC}"
    if grep -q "FLOMO_API_KEY=your_flomo_api_key_here" .env; then
        echo -e "${YELLOW}⚠️  警告: .env 文件中的 API Key 尚未配置${NC}"
    else
        echo -e "${GREEN}✅ API Key 已配置${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  .env 文件不存在（运行时需要）${NC}"
fi
echo ""

# 5. 检查虚拟环境
echo "🐍 检查虚拟环境..."
if [ -d ".venv" ]; then
    echo -e "${GREEN}✅ 虚拟环境已创建${NC}"
    
    # 检查是否安装了依赖
    if uv pip list | grep -q "fastmcp"; then
        echo -e "${GREEN}✅ 依赖已安装${NC}"
        echo "   已安装的主要包:"
        uv pip list | grep -E "fastmcp|httpx|pydantic|python-dotenv" | sed 's/^/   /'
    else
        echo -e "${YELLOW}⚠️  依赖未安装，请运行: uv sync${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  虚拟环境未创建，请运行: uv sync${NC}"
fi
echo ""

# 6. 检查文档
echo "📚 检查文档..."
check_file "README.md"
check_file "QUICKSTART.md"
check_file "CHEATSHEET.md"
echo ""

# 7. 运行语法检查
echo "🔍 检查 Python 语法..."
if uv run python -m py_compile src/*.py 2>/dev/null; then
    echo -e "${GREEN}✅ Python 语法检查通过${NC}"
else
    echo -e "${RED}❌ Python 语法检查失败${NC}"
fi
echo ""

# 8. 总结
echo "================================"
echo "📊 验证总结"
echo "================================"

if [ -f ".env" ] && ! grep -q "your_flomo_api_key_here" .env && [ -d ".venv" ]; then
    echo -e "${GREEN}✅ 项目已完全配置，可以运行！${NC}"
    echo ""
    echo "运行命令:"
    echo "  uv run flomo-mcp"
    echo "  或"
    echo "  make run"
elif [ -d ".venv" ]; then
    echo -e "${YELLOW}⚠️  项目已安装，但需要配置 API Key${NC}"
    echo ""
    echo "下一步:"
    echo "  1. 复制配置文件: cp .env.example .env"
    echo "  2. 编辑 .env 文件，填入你的 FLOMO_API_KEY"
    echo "  3. 运行服务器: uv run flomo-mcp"
else
    echo -e "${YELLOW}⚠️  项目需要初始化${NC}"
    echo ""
    echo "下一步:"
    echo "  1. 安装依赖: uv sync"
    echo "  2. 配置 API Key: cp .env.example .env && 编辑 .env"
    echo "  3. 运行服务器: uv run flomo-mcp"
fi

echo ""

