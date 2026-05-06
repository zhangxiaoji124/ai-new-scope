"""
PyInstaller 单文件入口：启动内置 HTTP 服务（后端 + 前端静态页）并打开浏览器。

默认监听 http://127.0.0.1:8765 ，避免与常见 8000 端口冲突。
环境变量：AI_NEWS_HOST、AI_NEWS_PORT
"""

from __future__ import annotations

import multiprocessing
import os
import webbrowser
from threading import Timer


def main() -> None:
    os.environ.setdefault("AI_NEWS_EXE", "1")
    host = os.environ.get("AI_NEWS_HOST", "127.0.0.1")
    port = int(os.environ.get("AI_NEWS_PORT", "8765"))

    def open_browser() -> None:
        webbrowser.open(f"http://{host}:{port}/")

    Timer(1.5, open_browser).start()

    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=host,
        port=port,
        log_level="info",
        reload=False,
    )


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
