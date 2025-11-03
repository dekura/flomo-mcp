# 快速开始指南

## 🚀 5 分钟快速上手

### 前置要求

确保已安装 [uv](https://github.com/astral-sh/uv)：

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 第一步：安装依赖

```bash
# 使用 uv 同步依赖（自动创建虚拟环境）
uv sync

# 如果需要开发工具
uv sync --extra dev
```

### 第二步：配置 API

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件，填入你的 Flomo API Key
# FLOMO_API_KEY=your_api_key_here
```

### 第三步：测试运行

```bash
# 使用 uv 运行服务器
uv run flomo-mcp

# 或者
uv run python run.py
```

### 第四步：在 Claude Desktop 中使用

1. 找到 Claude Desktop 配置文件：
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

2. 添加配置：

```json
{
  "mcpServers": {
    "flomo": {
      "command": "uv",
      "args": [
        "--directory",
        "/绝对路径/到/flomo-mcp",
        "run",
        "flomo-mcp"
      ],
      "env": {
        "FLOMO_API_KEY": "你的API密钥"
      }
    }
  }
}
```

3. 重启 Claude Desktop

4. 在对话中尝试：
   - "帮我创建一条 Flomo 笔记：今天学习了 MCP 协议"
   - "查看我最近的 10 条笔记"
   - "搜索包含'学习'的笔记"

## 💡 使用示例

### 创建笔记

```
你：帮我记录一下：今天完成了 MCP Server 的开发，标签是 #工作 #编程

AI 会调用 create_memo 工具创建笔记
```

### 查询笔记

```
你：给我看看最近的笔记

AI 会调用 get_recent_memos 工具
```

### 搜索笔记

```
你：搜索一下关于"Python"的笔记

AI 会调用 search_memos 工具
```

### 整理笔记

```
你：帮我整理一下标签为"学习"的笔记

AI 会使用 organize_notes_prompt 提示词，
然后调用相关工具来分析和整理笔记
```

## 🔧 常见问题

### Q: 如何获取 Flomo API Key？

A: 
1. 登录 Flomo 网页版 (https://flomoapp.com)
2. 进入设置页面
3. 找到 API 或开发者选项
4. 生成或复制你的 API Key

### Q: 服务器启动失败怎么办？

A: 检查以下几点：
1. 确认已安装 uv：`uv --version`
2. 确认已同步依赖：`uv sync`
3. 确认 `.env` 文件存在且配置正确
4. 确认 API Key 有效
5. 查看错误日志获取详细信息

### Q: Claude Desktop 无法连接？

A: 
1. 确认配置文件路径正确
2. 确认 `cwd` 使用绝对路径
3. 重启 Claude Desktop
4. 查看 Claude Desktop 的日志文件

### Q: 如何调试？

A:
1. 直接运行 `uv run python run.py` 查看输出
2. 在代码中添加 print 语句
3. 使用 Python 调试器：`uv run python -m pdb run.py`
4. 查看 uv 日志：`uv run --verbose flomo-mcp`

## 📚 下一步

- 阅读完整的 [README.md](README.md) 了解所有功能
- 查看 [src/server.py](src/server.py) 了解工具实现
- 自定义提示词模板以适应你的使用习惯
- 贡献代码或提出改进建议

## 🎉 开始使用吧！

现在你已经准备好使用 Flomo MCP Server 了。尽情享受 AI 助手帮你管理笔记的便利吧！

