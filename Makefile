.PHONY: help install dev run test format lint clean verify setup fix-ide

help:  ## 显示帮助信息
	@echo "可用命令："
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup:  ## 快速设置项目
	./scripts/setup.sh

verify:  ## 验证安装
	./scripts/verify.sh

fix-ide:  ## 修复 IDE 导入问题
	./scripts/fix-ide.sh

install:  ## 安装依赖
	uv sync

dev:  ## 安装开发依赖
	uv sync --extra dev

run:  ## 运行 MCP Server
	uv run flomo-mcp

test:  ## 运行测试
	uv run pytest

format:  ## 格式化代码
	uv run black src/ tests/
	uv run ruff check --fix src/ tests/

lint:  ## 检查代码
	uv run black --check src/ tests/
	uv run ruff check src/ tests/

clean:  ## 清理缓存文件
	rm -rf .venv
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	rm -rf **/__pycache__
	rm -rf **/*.pyc
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info

