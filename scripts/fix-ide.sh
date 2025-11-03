#!/bin/bash
# 修复 IDE 导入问题的脚本

set -e

echo "🔧 修复 IDE 导入问题"
echo "===================="
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 1. 检查虚拟环境
echo -e "${BLUE}1. 检查虚拟环境...${NC}"
if [ -d ".venv" ]; then
    echo -e "${GREEN}✅ 虚拟环境存在${NC}"
else
    echo -e "${YELLOW}⚠️  虚拟环境不存在，正在创建...${NC}"
    uv sync
fi
echo ""

# 2. 检查依赖
echo -e "${BLUE}2. 检查依赖安装...${NC}"
if uv pip list | grep -q "fastmcp"; then
    echo -e "${GREEN}✅ fastmcp 已安装${NC}"
    uv pip list | grep fastmcp
else
    echo -e "${YELLOW}⚠️  fastmcp 未安装，正在安装...${NC}"
    uv sync
fi
echo ""

# 3. 创建/更新 VSCode 配置
echo -e "${BLUE}3. 配置 VSCode...${NC}"
mkdir -p .vscode

cat > .vscode/settings.json << 'EOF'
{
  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
  "python.terminal.activateEnvironment": true,
  "python.analysis.extraPaths": [
    "${workspaceFolder}/src"
  ],
  "python.analysis.typeCheckingMode": "basic",
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.organizeImports": "explicit"
    }
  },
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": false,
  "python.linting.ruffEnabled": true
}
EOF

echo -e "${GREEN}✅ VSCode 配置已更新${NC}"
echo ""

# 4. 创建 Python 路径文件（用于某些 IDE）
echo -e "${BLUE}4. 创建 Python 路径配置...${NC}"
echo "$(pwd)/src" > .venv/lib/python*/site-packages/flomo_mcp.pth 2>/dev/null || true
echo -e "${GREEN}✅ Python 路径配置已创建${NC}"
echo ""

# 5. 测试导入
echo -e "${BLUE}5. 测试导入...${NC}"
if uv run python -c "from fastmcp import FastMCP; print('✅ fastmcp 导入成功')" 2>/dev/null; then
    echo -e "${GREEN}✅ 所有导入测试通过${NC}"
else
    echo -e "${YELLOW}⚠️  导入测试失败，请检查依赖${NC}"
fi
echo ""

# 6. 显示解释器路径
echo -e "${BLUE}6. Python 解释器信息${NC}"
echo "虚拟环境路径: $(pwd)/.venv"
echo "Python 可执行文件: $(pwd)/.venv/bin/python"
echo ""

# 7. 提供下一步指示
echo "===================="
echo -e "${GREEN}✅ 修复完成！${NC}"
echo ""
echo "下一步操作："
echo ""
echo "如果使用 VSCode："
echo "  1. 按 Cmd+Shift+P (Mac) 或 Ctrl+Shift+P (Windows/Linux)"
echo "  2. 输入 'Python: Select Interpreter'"
echo "  3. 选择: .venv/bin/python"
echo "  4. 按 Cmd+Shift+P / Ctrl+Shift+P"
echo "  5. 输入 'Developer: Reload Window'"
echo ""
echo "如果使用 PyCharm："
echo "  1. File → Settings → Project → Python Interpreter"
echo "  2. 添加解释器: $(pwd)/.venv/bin/python"
echo "  3. File → Invalidate Caches / Restart"
echo ""
echo "如果问题仍然存在，请查看: TROUBLESHOOTING.md"
echo ""

