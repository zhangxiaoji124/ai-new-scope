"""
项目配置模块

集中管理所有配置项，包括数据源、抓取间隔、热度参数等。
"""

from typing import Literal

# ── 数据源配置 ──────────────────────────────────────────
# 每个源包含：名称、URL、类型、权重（用于热度计算）

RSS_SOURCES: list[dict] = [
    {
        "name": "The Verge AI",
        "url": "https://www.theverge.com/ai-artificial-intelligence/rss.xml",
        "type": "rss",
        "weight": 0.9,
    },
    {
        "name": "TechCrunch AI",
        "url": "https://techcrunch.com/category/artificial-intelligence/feed/",
        "type": "rss",
        "weight": 0.9,
    },
    {
        "name": "VentureBeat",
        "url": "https://venturebeat.com/feed/",
        "type": "rss",
        "weight": 0.82,
    },
    {
        "name": "Ars Technica",
        "url": "https://feeds.arstechnica.com/arstechnica/index",
        "type": "rss",
        "weight": 0.85,
    },
    {
        "name": "机器之心",
        "url": "https://www.jiqizhixin.com/rss",
        "type": "rss",
        "weight": 0.8,
    },
    {
        "name": "量子位 RSS",
        "url": "https://www.qbitai.com/feed/",
        "type": "rss",
        "weight": 0.82,
    },
    {
        "name": "IT之家",
        "url": "https://www.ithome.com/rss/",
        "type": "rss",
        "weight": 0.72,
    },
    {
        "name": "MarkTechPost RSS",
        "url": "https://www.marktechpost.com/feed/",
        "type": "rss",
        "weight": 0.78,
    },
    {
        "name": "OpenAI Blog",
        "url": "https://openai.com/blog/rss.xml",
        "type": "rss",
        "weight": 1.0,
    },
    {
        "name": "Google AI Blog",
        "url": "https://ai.googleblog.com/feeds/posts/default",
        "type": "rss",
        "weight": 0.9,
    },
    {
        "name": "Meta AI Blog",
        "url": "https://ai.meta.com/blog/rss/",
        "type": "rss",
        "weight": 0.9,
    },
]

HN_SOURCES: list[dict] = [
    {
        "name": "HackerNews",
        "url": "https://hacker-news.firebaseio.com/v0/",
        "type": "api",
        "weight": 0.85,
    },
]

WEB_SOURCES: list[dict] = [
    {
        "name": "量子位",
        "url": "https://www.qbitai.com/",
        "type": "web",
        "weight": 0.8,
    },
    {
        "name": "MarkTechPost",
        "url": "https://www.marktechpost.com/",
        "type": "web",
        "weight": 0.7,
    },
]

# ── AI 关键词过滤（用于 HackerNews 等通用源）─────────────
AI_KEYWORDS: list[str] = [
    "AI",
    "artificial intelligence",
    "machine learning",
    "LLM",
    "GPT",
    "neural network",
    "deep learning",
    "transformer",
    "AGI",
    "large language model",
    "diffusion",
    "RLHF",
    "fine-tuning",
    "RAG",
    "agent",
    "Copilot",
    "ChatGPT",
    "Claude",
    "Gemini",
    "Llama",
    "OpenAI",
    "Anthropic",
]

# ── 定时任务配置 ─────────────────────────────────────────
SCRAPE_INTERVAL_SECONDS: int = 1800  # 30 分钟
INITIAL_SCRAPE_DELAY_SECONDS: int = 5  # 启动延迟

# ── 数据保留配置 ─────────────────────────────────────────
ARTICLE_TTL_SECONDS: int = 259_200  # 3 天
MAX_ARTICLES_PER_SOURCE: int = 200  # 每个源最多保留文章数

# ── 热度评分配置 ─────────────────────────────────────────
HOT_SCORE_DECAY_FACTOR: float = 0.5  # 衰减因子（越小衰减越快）
HOT_SCORE_DECAY_HALF_LIFE_HOURS: float = 6.0  # 半衰期（小时）

# ── 爬虫配置 ────────────────────────────────────────────
REQUEST_TIMEOUT_SECONDS: int = 30
REQUEST_MIN_DELAY_SECONDS: float = 1.0
REQUEST_MAX_DELAY_SECONDS: float = 3.0
MAX_RETRIES: int = 3
USER_AGENTS: list[str] = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]

# ── 服务器配置 ───────────────────────────────────────────
HOST: str = "0.0.0.0"
PORT: int = 8000
RELOAD: bool = True

# ── 日志配置 ────────────────────────────────────────────
LOG_FORMAT: str = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_LEVEL: str = "INFO"
