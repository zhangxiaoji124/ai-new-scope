"""
AI 热点新闻实时抓取服务 - 主入口

FastAPI 应用，提供 REST API 和 WebSocket 实时推送。
使用 APScheduler 定时抓取多源 AI 新闻。
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from backend.config import (
    HN_SOURCES,
    HOT_SCORE_DECAY_HALF_LIFE_HOURS,
    INITIAL_SCRAPE_DELAY_SECONDS,
    LOG_FORMAT,
    LOG_LEVEL,
    RSS_SOURCES,
    SCRAPE_INTERVAL_SECONDS,
    WEB_SOURCES,
    HOST,
    PORT,
    RELOAD,
)
from backend.models.article import Article
from backend.scraper.hn_scraper import HackerNewsScraper
from backend.scraper.rss_scraper import RssScraper
from backend.scraper.web_scraper import WebScraper

# ── 日志配置 ─────────────────────────────────────────────
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)

# ── 应用初始化 ───────────────────────────────────────────
app = FastAPI(
    title="AI 热点速递",
    description="实时抓取多源 AI 热点新闻的 API 服务",
    version="1.0.0",
)

# CORS（允许前端开发服务器跨域）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 全局状态 ─────────────────────────────────────────────
articles_store: dict[str, Article] = {}  # url -> Article
source_status: dict[str, dict] = {}  # source_name -> status
websocket_clients: set[WebSocket] = set()
scheduler = AsyncIOScheduler()
scrape_lock = asyncio.Lock()


def _init_scrapers() -> list:
    """初始化所有抓取器实例"""
    scrapers = []

    # RSS 抓取器
    for src in RSS_SOURCES:
        scrapers.append(RssScraper(
            name=src["name"],
            feed_url=src["url"],
            weight=src["weight"],
        ))

    # HN API 抓取器
    for src in HN_SOURCES:
        scrapers.append(HackerNewsScraper(weight=src["weight"]))

    # Web 爬虫
    for src in WEB_SOURCES:
        if "qbitai" in src["url"]:
            scrapers.append(WebScraper(
                name=src["name"],
                page_url=src["url"],
                article_selector="article, .post, .entry",
                title_selector="h2 a, h3 a, .entry-title a",
                summary_selector=".entry-summary, .post-excerpt, p",
                weight=src["weight"],
            ))
        elif "marktechpost" in src["url"]:
            scrapers.append(WebScraper(
                name=src["name"],
                page_url=src["url"],
                article_selector="article, .post",
                title_selector="h2 a, .entry-title a",
                summary_selector=".entry-summary, p",
                weight=src["weight"],
            ))

    return scrapers


SCRAPERS = _init_scrapers()


def _calculate_hot_score(article: Article) -> float:
    """
    计算文章热度评分

    考虑因素：
    - 基础分（来源权重 * 50）
    - 时间衰减（指数衰减，半衰期可配）
    - HN 等源自带分数

    Args:
        article: 文章对象

    Returns:
        最终热度评分（0-100）
    """
    base_score = article.hot_score if article.hot_score > 0 else 50.0

    # 时间衰减
    now = datetime.now(timezone.utc)
    if article.published_at:
        age_hours = (now - article.published_at).total_seconds() / 3600
    else:
        age_hours = (now - article.fetched_at).total_seconds() / 3600

    if age_hours > 0:
        decay = 2 ** (-age_hours / HOT_SCORE_DECAY_HALF_LIFE_HOURS)
    else:
        decay = 1.0

    score = base_score * decay
    return round(max(0.0, min(100.0, score)), 1)


def _merge_articles(new_articles: list[Article]) -> list[Article]:
    """
    合并新抓取的文章到存储中；已存在的 URL 会更新内容并保留原 id。

    Returns:
        本次新插入的文章列表（用于 WebSocket 推送）
    """
    now = datetime.now(timezone.utc)
    newly_inserted: list[Article] = []

    for article in new_articles:
        if not article.url:
            continue

        article.hot_score = _calculate_hot_score(article)
        article.fetched_at = now

        existing = articles_store.get(article.url)
        if existing is not None:
            article.id = existing.id

        articles_store[article.url] = article

        if existing is None:
            newly_inserted.append(article)

    return newly_inserted


async def scrape_all() -> tuple[dict[str, int], list[Article]]:
    """
    执行所有抓取器的批量抓取

    Returns:
        (各源抓取条数统计, 本次全局新增文章列表)
    """
    async with scrape_lock:
        results: dict[str, int] = {}
        fresh_articles: list[Article] = []
        tasks = []

        for scraper in SCRAPERS:
            tasks.append(_scrape_single(scraper))

        scraper_results = await asyncio.gather(*tasks, return_exceptions=True)

        for scraper, result in zip(SCRAPERS, scraper_results):
            if isinstance(result, Exception):
                logger.error("抓取失败 [%s]: %s", scraper.name, result)
                inserted: list[Article] = []
                batch_len = 0
            else:
                inserted = _merge_articles(result)
                fresh_articles.extend(inserted)
                batch_len = len(result)
                results[scraper.name] = batch_len

            source_status[scraper.name] = {
                "last_fetch": datetime.now(timezone.utc).isoformat(),
                "article_count": batch_len,
                "new_count": len(inserted),
                "status": "error" if isinstance(result, Exception) else "ok",
            }

        _cleanup_expired()

        return results, fresh_articles


async def _scrape_single(scraper) -> list[Article]:
    """抓取单个源"""
    try:
        return await scraper.scrape()
    except Exception as e:
        logger.exception("抓取异常 [%s]: %s", scraper.name, e)
        return []


def _cleanup_expired() -> None:
    """清理超过 TTL 的旧文章"""
    from backend.config import ARTICLE_TTL_SECONDS

    now = datetime.now(timezone.utc)
    expired_urls = [
        url
        for url, article in articles_store.items()
        if (now - article.fetched_at).total_seconds() > ARTICLE_TTL_SECONDS
    ]
    for url in expired_urls:
        del articles_store[url]

    if expired_urls:
        logger.info("清理过期文章 %d 篇", len(expired_urls))


# ── WebSocket 广播 ───────────────────────────────────────


async def broadcast_new_articles(articles: list[Article]) -> None:
    """通过 WebSocket 广播新文章"""
    global websocket_clients

    if not websocket_clients:
        return

    payload = json.dumps(
        [a.model_dump(mode="json") for a in articles],
        ensure_ascii=False,
    )
    dead_clients: set[WebSocket] = set()
    for ws in websocket_clients:
        try:
            await ws.send_text(payload)
        except Exception:
            dead_clients.add(ws)

    websocket_clients -= dead_clients


# ── 定时任务 ─────────────────────────────────────────────


async def scheduled_scrape() -> None:
    """定时抓取任务"""
    logger.info("定时抓取开始...")
    results, fresh = await scrape_all()
    total = sum(results.values())
    new_total = len(fresh)
    logger.info("定时抓取完成: 共 %d 条抓取批次 (%d 篇新增入库)", total, new_total)

    if fresh:
        await broadcast_new_articles(fresh)


# ── API 路由 ─────────────────────────────────────────────


@app.on_event("startup")
async def startup() -> None:
    """应用启动：启动定时任务并执行首次抓取"""
    scheduler.add_job(
        scheduled_scrape,
        "interval",
        seconds=SCRAPE_INTERVAL_SECONDS,
        id="scrape_news",
        replace_existing=True,
    )
    scheduler.start()

    # 延迟几秒后执行首次抓取
    async def initial_scrape() -> None:
        await asyncio.sleep(INITIAL_SCRAPE_DELAY_SECONDS)
        logger.info("首次抓取启动...")
        await scheduled_scrape()

    asyncio.create_task(initial_scrape())


@app.on_event("shutdown")
async def shutdown() -> None:
    """应用关闭"""
    scheduler.shutdown(wait=False)


@app.get("/api/news")
async def get_news(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    source: Optional[str] = Query(None, description="按来源筛选"),
    tag: Optional[str] = Query(None, description="按标签筛选"),
    search: Optional[str] = Query(None, description="搜索标题/摘要"),
) -> dict:
    """
    获取新闻列表（分页 + 筛选）

    Args:
        page: 页码
        page_size: 每页数量
        source: 来源过滤
        tag: 标签过滤
        search: 搜索关键词

    Returns:
        包含文章列表和分页信息的字典
    """
    articles = list(articles_store.values())

    # 筛选
    if source:
        articles = [a for a in articles if a.source == source]
    if tag:
        articles = [a for a in articles if tag.lower() in [t.lower() for t in a.tags]]
    if search:
        kw = search.lower()
        articles = [
            a for a in articles
            if kw in a.title.lower() or kw in a.summary.lower()
        ]

    # 按热度排序
    articles.sort(key=lambda a: a.hot_score, reverse=True)

    # 分页
    total = len(articles)
    start = (page - 1) * page_size
    end = start + page_size
    page_articles = articles[start:end]

    return {
        "items": [a.model_dump(mode="json") for a in page_articles],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@app.get("/api/news/hot")
async def get_hot_news(
    top_n: int = Query(20, ge=1, le=100, description="返回条数"),
) -> dict:
    """
    获取当前最热新闻 Top N

    Args:
        top_n: 返回条数

    Returns:
        热度排行榜
    """
    articles = list(articles_store.values())
    articles.sort(key=lambda a: a.hot_score, reverse=True)
    top_articles = articles[:top_n]

    return {
        "items": [a.model_dump(mode="json") for a in top_articles],
        "count": len(top_articles),
    }


@app.get("/api/sources")
async def get_sources() -> dict:
    """
    获取所有数据源状态

    Returns:
        各数据源的抓取状态
    """
    return {
        "sources": [
            {
                "name": s.name,
                "status": source_status.get(s.name, {}).get("status", "pending"),
                "last_fetch": source_status.get(s.name, {}).get("last_fetch"),
                "article_count": source_status.get(s.name, {}).get("article_count", 0),
                "new_count": source_status.get(s.name, {}).get("new_count", 0),
            }
            for s in SCRAPERS
        ],
        "total_articles": len(articles_store),
    }


@app.post("/api/refresh")
async def refresh_news() -> dict:
    """
    手动触发抓取

    Returns:
        抓取结果统计
    """
    logger.info("手动触发抓取...")
    results, fresh = await scrape_all()
    total = sum(results.values())
    new_total = len(fresh)

    if fresh:
        await broadcast_new_articles(fresh)

    return {
        "message": "抓取完成",
        "sources": results,
        "total": total,
        "new_articles": new_total,
    }


@app.websocket("/api/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    """
    WebSocket 实时推送

    新文章抓取完成后自动推送给所有连接的客户端。
    """
    await websocket.accept()
    websocket_clients.add(websocket)
    logger.info("WebSocket 客户端已连接")
    try:
        while True:
            # 保持连接，接收心跳
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.warning("WebSocket 连接异常: %s", e)
    finally:
        websocket_clients.discard(websocket)
        logger.info("WebSocket 客户端已断开")


# ── 打包 exe：挂载前端静态页（必须在所有 API / WS 路由之后注册）────────


def _resolve_frontend_static_dir() -> Optional[str]:
    """
    PyInstaller 冻结态：静态文件位于 sys._MEIPASS/web/dist。
    也可通过环境变量 AI_NEWS_STATIC_ROOT 指定目录（手动放置的前端 build）。
    """
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", "") or os.path.dirname(sys.executable)
        candidate = os.path.join(base, "web", "dist")
        if os.path.isdir(candidate):
            return candidate
    env = os.environ.get("AI_NEWS_STATIC_ROOT")
    if env and os.path.isdir(env):
        return env
    return None


def _mount_frontend_static() -> None:
    static_dir = _resolve_frontend_static_dir()
    if not static_dir:
        return
    from fastapi.staticfiles import StaticFiles

    logger.info("挂载前端静态资源: %s", static_dir)
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")


_mount_frontend_static()


# ── 启动入口 ─────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=HOST,
        port=PORT,
        reload=RELOAD,
        log_level=LOG_LEVEL.lower(),
    )
