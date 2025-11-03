# Flomo MCP Server

基于 Python + fastMCP 实现的 Flomo 笔记 MCP Server，让 AI 助手能够直接操作你的 Flomo 笔记。

## ✨ 功能特性

- 📝 **创建笔记**：快速创建带标签的 Flomo 笔记
- 📋 **查询笔记**：获取最近的笔记列表，支持按标签筛选
- 🔍 **搜索笔记**：根据关键词搜索笔记内容
- ✏️ **更新笔记**：修改已有笔记的内容和标签
- 🗑️ **删除笔记**：删除指定的笔记
- 🏷️ **标签管理**：查看所有标签
- 🤖 **智能提示**：内置提示词模板，帮助 AI 更好地使用工具

## 📦 安装

### 前置要求

- Python 3.10 或更高版本
- [uv](https://github.com/astral-sh/uv) - 快速的 Python 包管理器

安装 uv（如果还没有安装）：

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# 或使用 pip
pip install uv
```

### 方式一：使用快速设置脚本（推荐）

```bash
# 克隆项目
git clone <your-repo-url>
cd flomo-mcp

# Linux/Mac
./scripts/setup.sh

# Windows PowerShell
.\scripts\setup.ps1
```

脚本会自动：
- 检查并安装 uv
- 安装项目依赖
- 创建 .env 配置文件

### 方式二：手动安装

#### 1. 克隆项目

```bash
git clone <your-repo-url>
cd flomo-mcp
```

#### 2. 使用 uv 安装依赖

```bash
# 同步依赖（会自动创建虚拟环境）
uv sync

# 或者安装开发依赖
uv sync --extra dev
```

#### 3. 激活虚拟环境（可选）

```bash
# uv 会自动管理虚拟环境，但如果需要手动激活：
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate  # Windows
```

## ⚙️ 配置

### 1. 创建配置文件

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

### 2. 配置 Flomo API

编辑 `.env` 文件，填入你的 Flomo API 信息：

```env
FLOMO_API_URL=https://flomoapp.com/api
FLOMO_API_KEY=your_flomo_api_key_here
FLOMO_TIMEOUT=30
```

> **获取 API Key**：登录 Flomo 网页版，在设置中找到 API 相关配置获取你的 API Key。

## ✅ 验证安装

在运行服务器之前，先验证安装是否成功：

```bash
# 检查 uv 版本
uv --version

# 检查 Python 版本
uv run python --version

# 检查依赖是否安装
uv pip list

# 运行测试（可选）
make test
```

## 🚀 使用方法

### 启动 MCP Server

使用 uv 运行：

```bash
# 方式 1: 使用 uv run（推荐）
uv run flomo-mcp

# 方式 2: 使用 Python 模块
uv run python -m src.server

# 方式 3: 使用启动脚本
uv run python run.py

# 方式 4: 使用 Makefile
make run
```

或者激活虚拟环境后直接运行：

```bash
source .venv/bin/activate
flomo-mcp
# 或
python -m src.server
```

### 在 Claude Desktop 中配置

编辑 Claude Desktop 的配置文件：

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

添加以下配置：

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
        "FLOMO_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

或者使用 Python 直接运行：

```json
{
  "mcpServers": {
    "flomo": {
      "command": "uv",
      "args": [
        "--directory",
        "/绝对路径/到/flomo-mcp",
        "run",
        "python",
        "-m",
        "src.server"
      ],
      "env": {
        "FLOMO_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

## 🛠️ 可用工具

### 1. create_memo
创建新笔记

```python
create_memo(content="今天学习了 MCP", tags=["学习", "技术"])
```

### 2. get_recent_memos
获取最近的笔记

```python
get_recent_memos(limit=10, tag="学习")
```

### 3. search_memos
搜索笔记

```python
search_memos(query="MCP", limit=10)
```

### 4. get_memo_detail
获取笔记详情

```python
get_memo_detail(slug="memo-slug-id")
```

### 5. update_memo
更新笔记

```python
update_memo(slug="memo-slug-id", content="更新后的内容", tags=["新标签"])
```

### 6. delete_memo
删除笔记

```python
delete_memo(slug="memo-slug-id")
```

### 7. get_all_tags
获取所有标签

```python
get_all_tags()
```

## 📚 资源 (Resources)

- `flomo://memos/recent` - 最近的 20 条笔记
- `flomo://tags` - 所有标签列表

## 💡 提示词 (Prompts)

- `quick_note_prompt` - 快速记笔记的提示词模板
- `organize_notes_prompt` - 整理笔记的提示词模板

## 🧪 开发

### 使用 Makefile（推荐）

项目提供了 Makefile 来简化常用命令：

```bash
# 查看所有可用命令
make help

# 安装依赖
make install

# 安装开发依赖
make dev

# 运行服务器
make run

# 运行测试
make test

# 格式化代码
make format

# 检查代码
make lint

# 清理缓存
make clean
```

### 手动使用 uv 命令

#### 安装开发依赖

```bash
uv sync --extra dev
```

#### 运行测试

```bash
uv run pytest
```

#### 代码格式化

```bash
uv run black src/
uv run ruff check src/
```

#### 添加新依赖

```bash
# 添加运行时依赖
uv add package-name

# 添加开发依赖
uv add --dev package-name

# 移除依赖
uv remove package-name
```

## 🐛 故障排除

遇到问题？查看 [故障排除指南](TROUBLESHOOTING.md)，包含：

- IDE 导入错误（红线问题）
- 依赖安装失败
- 运行时错误
- Claude Desktop 连接问题
- 完整的诊断工具

## 📝 项目结构

```
flomo-mcp/
├── src/
│   ├── __init__.py          # 包初始化
│   ├── config.py            # 配置管理
│   ├── flomo_client.py      # Flomo API 客户端
│   └── server.py            # MCP Server 主文件
├── tests/
│   ├── __init__.py
│   └── test_flomo_client.py # 单元测试
├── scripts/
│   ├── setup.sh             # Linux/Mac 快速设置脚本
│   └── setup.ps1            # Windows 快速设置脚本
├── .env.example             # 环境变量示例
├── .gitignore              # Git 忽略文件
├── .python-version         # Python 版本指定
├── pyproject.toml          # 项目配置（uv 管理）
├── Makefile                # 常用命令快捷方式
├── README.md               # 项目文档
├── QUICKSTART.md           # 快速开始指南
└── run.py                  # 启动脚本
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔗 相关链接

- [Flomo 官网](https://flomoapp.com/)
- [fastMCP 文档](https://github.com/jlowin/fastmcp)
- [MCP 协议](https://modelcontextprotocol.io/)
