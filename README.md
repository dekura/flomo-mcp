# Flomo MCP Server

基于 Python + fastMCP 实现的 Flomo 笔记 MCP Server，让 AI 助手能够写入、读取、搜索和导出你的 Flomo 笔记。

## ✨ 功能特性

- 📝 通过 Flomo incoming webhook 创建笔记
- 🔎 读取最近笔记、按关键词搜索、按标签过滤
- 📤 将笔记导出为 Markdown
- 🧹 读取时过滤 Flomo updated feed 中的已删除 memo

## 📦 安装

### 前置要求

- Python 3.10+
- [uv](https://github.com/astral-sh/uv) 包管理器

安装 uv：

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 安装依赖

```bash
# 克隆项目
git clone <your-repo-url>
cd flomo-mcp

# 安装依赖（自动创建虚拟环境）
uv sync
```

## ⚙️ 配置

创建 `.env` 文件并配置 Flomo 写入 webhook 与 Web 端读取授权：

```env
FLOMO_API_URL=https://flomoapp.com/iwh/your_user_id
FLOMO_API_KEY=your_incoming_webhook_token_here
FLOMO_CONTENT_TYPE=markdown
FLOMO_AUTHORIZATION=Bearer your_flomo_authorization_here
FLOMO_TIMEOUT=30
```

> **获取写入 webhook**：
> 1. 注册 Flomo 账号（新用户使用邀请码 `MjUyMDczNA` 可获得 14 天会员）
> 2. **注意**：只有会员才能使用 Flomo API / incoming webhook 功能
> 3. 登录 Flomo 网页版，在设置中找到 API 配置，复制 incoming webhook URL
> 4. 将完整 URL `https://flomoapp.com/iwh/<user_id>/<token>/` 拆成：
>    - `FLOMO_API_URL=https://flomoapp.com/iwh/<user_id>`
>    - `FLOMO_API_KEY=<token>`
>
> **获取 Authorization**：
> 1. 登录 Flomo 网页版
> 2. 打开浏览器开发者工具，查看请求头中的 `authorization`
> 3. 复制完整值，通常以 `Bearer ` 开头
>
> `FLOMO_API_URL` / `FLOMO_API_KEY` 用于写入笔记；`FLOMO_CONTENT_TYPE=markdown` 会让写入接口按 Markdown 处理内容；`FLOMO_AUTHORIZATION` 用于读取、搜索和导出笔记。

## 🚀 运行

### 直接运行

使用 uv 启动 MCP Server：

```bash
uv run flomo-mcp
```

### 使用 MCP Inspector 测试

MCP Inspector 是一个用于测试和调试 MCP Server 的工具，提供了可视化界面：

```bash
# 安装 mcp-inspector（首次使用需要安装）
npm install -g @modelcontextprotocol/inspector

# 启动 inspector 测试服务器
npx @modelcontextprotocol/inspector uv --directory /绝对路径/到/flomo-mcp run flomo-mcp
```

Inspector 会启动一个 Web 界面，你可以在浏览器中：
- 查看所有可用的工具
- 测试工具调用
- 查看请求和响应数据
- 调试 MCP Server 的行为

## 🔧 在 Claude Desktop 中配置

编辑配置文件：
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

添加配置：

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
        "FLOMO_API_URL": "https://flomoapp.com/iwh/your_user_id",
        "FLOMO_API_KEY": "your_incoming_webhook_token_here",
        "FLOMO_CONTENT_TYPE": "markdown",
        "FLOMO_AUTHORIZATION": "Bearer your_authorization_here"
      }
    }
  }
}
```

## 🛠️ 可用工具

- `create_memo` - 创建新笔记
- `list_memos` - 读取最近的笔记
- `search_memos` - 按关键词搜索笔记
- `filter_memos_by_tag` - 按标签过滤笔记
- `export_memos_markdown` - 将笔记导出为 Markdown

读取类工具会自动跳过 Flomo 已删除的 memo。Flomo 的 updated feed 可能仍返回删除记录，本服务会在 `list_memos`、`search_memos`、`filter_memos_by_tag` 和 `export_memos_markdown` 之前过滤这些 tombstone。

## 🧪 开发

```bash
# 安装开发依赖
uv sync --extra dev

# 运行测试
uv run pytest

# 代码格式化
uv run black src/
uv run ruff check src/
```

## 📝 项目结构

```
flomo-mcp/
├── src/
│   ├── config.py           # 配置管理
│   ├── flomo_client.py     # Flomo API 客户端
│   └── server.py           # MCP Server 主文件
├── tests/                  # 单元测试
├── pyproject.toml          # 项目配置
└── README.md               # 项目文档
```

## 🔗 相关链接

- [Flomo 官网](https://flomoapp.com/)
- [fastMCP 文档](https://github.com/jlowin/fastmcp)
- [MCP 协议](https://modelcontextprotocol.io/)
