# AI 热点速递 🧠🔥

实时抓取多源 AI 热点新闻的聚合服务（FastAPI 后端 + React/Vite 仪表盘）。

## 功能特点

- **多源聚合** — RSS、HackerNews API、可选网页爬虫
- **热度排行** — 来源权重与时间衰减
- **实时推送** — WebSocket 推送新增文章
- **仪表盘** — Tailwind CSS + DaisyUI，深色模式、搜索、无限滚动、移动端 Tab / 抽屉

## 环境要求

- **后端**：Python **3.12**（推荐；3.14 等版本可能缺少可用的 pydantic-core 预编译包）
- **前端**：Node.js **18+**（Docker 构建使用 Node 20）
- **Docker**（可选）：用于一键编排或与 README 中的镜像构建保持一致

## 后端

在项目根目录 `ai-news-hub/` 下执行：

```bash
py -3.12 -m pip install -r backend/requirements.txt
py -3.12 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

或使用：

```bash
py -3.12 -m backend.main
```

接口文档：<http://localhost:8000/docs>

说明：`beautifulsoup4` 使用 **`html.parser`**，无需单独安装 `lxml`。

## 前端

```bash
cd frontend
npm install
npm run dev
```

开发服务器：<http://localhost:5173>（已将 `/api` 代理到 `http://localhost:8000`，可与后端同时本地调试）。

生产构建：

```bash
cd frontend
npm run build
```

可选环境变量见 `frontend/.env.example`（`VITE_API_BASE_URL` 留空时使用同源 `/api`，适配 nginx 反代）。

## 自动化测试

仍在 **`ai-news-hub/`** 根目录：

```bash
py -3.12 -m pip install -r backend/requirements-dev.txt
py -3.12 -m pytest
```

当前包含 REST 路由冒烟测试（`backend/tests/test_api.py`）。

本轮实测：**前端 `npm run build` 成功**；**`py -3.12 -m pytest` 3 passed**。

## Windows 单文件 exe（内置后端 + 前端静态页）

使用 **PyInstaller** 打成单个 **`dist/AI-News-Hub.exe`**：双击后会监听 **http://127.0.0.1:8765**（默认端口，避免与 8000 冲突），并尝试打开浏览器；控制台窗口保留日志。

构建步骤（在 **`ai-news-hub/`**）：

```powershell
.\.venv\Scripts\pip install -r requirements-build.txt
.\scripts\build-exe.ps1
```

生成物：**`ai-news-hub/dist/AI-News-Hub.exe`**。

可选环境变量：`AI_NEWS_HOST`、`AI_NEWS_PORT`（启动 exe 前在系统或快捷方式里设置）。

## 一键本地跑通（无 Docker）

在 **`ai-news-hub/`** 下用 PowerShell 执行（会自动新开窗口跑后端，本窗口跑前端）：

```powershell
.\scripts\run-full-stack.ps1
```

浏览器打开 **http://127.0.0.1:5173**；API 文档 **http://127.0.0.1:8000/docs**。首次抓取有延迟，可在页面点「刷新」或请求 `POST /api/refresh`。

## Docker（可选）

### Windows：安装 Docker Desktop

当前环境若执行 `docker` 提示找不到命令，需要本机安装并启动引擎：

1. 打开官网下载并安装：[Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)
2. 安装完成后**重启电脑**（若安装程序提示）。
3. 启动 **Docker Desktop**，托盘图标就绪后再执行下方命令。

有 `winget` 时可尝试（可能仍需图形界面完成组件勾选）：

```powershell
winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
```

### 启动编排

在 **`ai-news-hub/`** 目录：

```powershell
.\scripts\run-docker.ps1
```

或：

```bash
docker compose up --build
```

- **聚合入口**：浏览器打开 **http://localhost:8080**（`FRONTEND_PORT`，默认 8080），前端与 `/api/` 同源，无需配置 `VITE_API_BASE_URL`。
- **直连后端**（调试）：**http://localhost:8000**（`BACKEND_PORT`）。
- 可选：在 `ai-news-hub/` 放置 `.env` 覆盖端口，例如 `BACKEND_PORT=8001`、`FRONTEND_PORT=8081`（Compose 会自动读取该文件做变量替换）。

nginx 配置见 `frontend/nginx.conf`。

## API 一览

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/news` | 分页列表 / 筛选 / 搜索 |
| GET | `/api/news/hot` | Top N |
| GET | `/api/sources` | 数据源状态 |
| POST | `/api/refresh` | 手动抓取 |
| WS | `/api/ws` | 实时推送 |

## 项目结构（节选）

```
ai-news-hub/
├── backend/
│   ├── main.py
│   ├── Dockerfile
│   ├── tests/
│   └── scraper/
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── src/
├── docker-compose.yml
├── pytest.ini
└── README.md
```

## License

MIT
