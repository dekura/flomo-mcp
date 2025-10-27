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

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd flomo-mcp
```

### 2. 创建虚拟环境

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -e .
```

或安装开发依赖：

```bash
pip install -e ".[dev]"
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

## 🚀 使用方法

### 启动 MCP Server

```bash
python -m src.server
```

或使用提供的启动脚本：

```bash
python run.py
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
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/flomo-mcp",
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

### 运行测试

```bash
pytest
```

### 代码格式化

```bash
black src/
ruff check src/
```

## 📝 项目结构

```
flomo-mcp/
├── src/
│   ├── __init__.py          # 包初始化
│   ├── config.py            # 配置管理
│   ├── flomo_client.py      # Flomo API 客户端
│   └── server.py            # MCP Server 主文件
├── .env.example             # 环境变量示例
├── .gitignore              # Git 忽略文件
├── pyproject.toml          # 项目配置
├── README.md               # 项目文档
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
