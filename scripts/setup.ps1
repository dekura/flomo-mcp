# Flomo MCP Server 快速设置脚本 (Windows PowerShell)

Write-Host "🚀 Flomo MCP Server 快速设置" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# 检查 uv 是否安装
try {
    $uvVersion = uv --version
    Write-Host "✅ uv 已安装: $uvVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ uv 未安装" -ForegroundColor Red
    Write-Host "正在安装 uv..." -ForegroundColor Yellow
    irm https://astral.sh/uv/install.ps1 | iex
    Write-Host "✅ uv 安装完成" -ForegroundColor Green
}

# 同步依赖
Write-Host ""
Write-Host "📦 安装依赖..." -ForegroundColor Yellow
uv sync

# 检查 .env 文件
if (-not (Test-Path .env)) {
    Write-Host ""
    Write-Host "⚠️  .env 文件不存在" -ForegroundColor Yellow
    Write-Host "正在从 .env.example 创建..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✅ .env 文件已创建" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  请编辑 .env 文件并填入你的 FLOMO_API_KEY" -ForegroundColor Yellow
    Write-Host "   编辑命令: notepad .env" -ForegroundColor Yellow
} else {
    Write-Host "✅ .env 文件已存在" -ForegroundColor Green
}

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "✅ 设置完成！" -ForegroundColor Green
Write-Host ""
Write-Host "下一步：" -ForegroundColor Cyan
Write-Host "  1. 编辑 .env 文件，填入你的 FLOMO_API_KEY"
Write-Host "  2. 运行服务器: uv run flomo-mcp"
Write-Host "  3. 或查看 README.md 了解更多"
Write-Host ""

