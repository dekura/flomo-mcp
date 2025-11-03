# 迁移到 uv 包管理器

本文档说明项目如何从传统的 pip/venv 迁移到 uv 包管理器。

## 🎯 为什么使用 uv？

- **⚡ 极快的速度**：比 pip 快 10-100 倍
- **🔒 可靠的依赖解析**：更好的依赖冲突检测和解决
- **📦 统一的工具链**：集成了虚拟环境、包安装、项目管理
- **🔄 兼容性好**：完全兼容 pip 和 PyPI
- **💾 磁盘空间优化**：全局缓存减少重复下载

## 📋 主要变化

### 1. 项目配置文件

**pyproject.toml** 更新：
- 添加了 `[project.scripts]` 定义命令行入口
- 更新 `build-backend` 为 `hatchling`

### 2. 新增文件

- `.python-version` - 指定 Python 版本
- `Makefile` - 提供便捷的命令快捷方式
- `scripts/setup.sh` - Linux/Mac 快速设置脚本
- `scripts/setup.ps1` - Windows 快速设置脚本
- `UV_MIGRATION.md` - 本迁移指南

### 3. 更新的文件

- `README.md` - 更新安装和使用说明
- `QUICKSTART.md` - 更新快速开始指南
- `.gitignore` - 添加 uv 相关忽略项
- `src/server.py` - 添加 `main()` 函数作为入口点

## 🔄 命令对照表

| 操作 | 旧命令 (pip/venv) | 新命令 (uv) |
|------|------------------|-------------|
| 创建虚拟环境 | `python -m venv venv` | `uv venv` (自动) |
| 激活虚拟环境 | `source venv/bin/activate` | 不需要（uv 自动管理） |
| 安装依赖 | `pip install -e .` | `uv sync` |
| 安装开发依赖 | `pip install -e ".[dev]"` | `uv sync --extra dev` |
| 添加包 | `pip install package` | `uv add package` |
| 添加开发包 | `pip install --dev package` | `uv add --dev package` |
| 移除包 | `pip uninstall package` | `uv remove package` |
| 运行脚本 | `python script.py` | `uv run python script.py` |
| 运行命令 | `flomo-mcp` | `uv run flomo-mcp` |
| 运行测试 | `pytest` | `uv run pytest` |
| 更新依赖 | `pip install --upgrade package` | `uv add --upgrade package` |

## 🚀 快速迁移步骤

### 对于新用户

直接使用快速设置脚本：

```bash
# Linux/Mac
./scripts/setup.sh

# Windows
.\scripts\setup.ps1
```

### 对于现有用户

如果你已经使用 pip/venv 安装了项目：

1. **安装 uv**：
   ```bash
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. **删除旧的虚拟环境**（可选）：
   ```bash
   rm -rf venv/
   ```

3. **使用 uv 同步依赖**：
   ```bash
   uv sync
   ```

4. **测试运行**：
   ```bash
   uv run flomo-mcp
   ```

## 💡 使用技巧

### 1. 使用 Makefile

项目提供了 Makefile 简化常用操作：

```bash
make help      # 查看所有命令
make install   # 安装依赖
make run       # 运行服务器
make test      # 运行测试
make format    # 格式化代码
```

### 2. 不需要激活虚拟环境

使用 `uv run` 前缀，uv 会自动使用项目的虚拟环境：

```bash
# 不需要 source .venv/bin/activate
uv run python script.py
uv run pytest
uv run flomo-mcp
```

### 3. 全局缓存

uv 使用全局缓存，多个项目共享相同的包，节省磁盘空间和下载时间。

### 4. 锁文件

uv 会生成 `uv.lock` 文件（类似 `package-lock.json`），确保依赖版本一致。
建议将此文件提交到版本控制。

## 🔧 Claude Desktop 配置更新

更新 Claude Desktop 配置以使用 uv：

**旧配置**：
```json
{
  "mcpServers": {
    "flomo": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/flomo-mcp"
    }
  }
}
```

**新配置**：
```json
{
  "mcpServers": {
    "flomo": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/flomo-mcp",
        "run",
        "flomo-mcp"
      ],
      "env": {
        "FLOMO_API_KEY": "your_api_key"
      }
    }
  }
}
```

## ❓ 常见问题

### Q: 我还能使用 pip 吗？

A: 可以，但不推荐。uv 完全兼容 pip，但使用 uv 可以获得更好的性能和体验。

### Q: uv.lock 文件需要提交吗？

A: 推荐提交。这确保所有开发者使用相同的依赖版本。

### Q: 如何更新所有依赖？

A: 使用 `uv sync --upgrade` 更新所有依赖到最新兼容版本。

### Q: uv 在哪里存储虚拟环境？

A: 默认在项目根目录的 `.venv/` 文件夹中。

### Q: 如何查看已安装的包？

A: 使用 `uv pip list` 或激活虚拟环境后使用 `pip list`。

## 📚 更多资源

- [uv 官方文档](https://github.com/astral-sh/uv)
- [uv 快速开始](https://docs.astral.sh/uv/getting-started/)
- [从 pip 迁移到 uv](https://docs.astral.sh/uv/pip/compatibility/)

## 🎉 享受更快的开发体验！

现在你可以享受 uv 带来的极速包管理体验了！

