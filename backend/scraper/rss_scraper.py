"""
RSS 源抓取器模块

支持标准 RSS 2.0 和 Atom 格式的数据源抓取。
"""

import logging
from datetime import datetime, timezone
from typing import Optional

import feedparser
import httpx
from bs4 import BeautifulSoup

from backend.config import REQUEST_TIMEOUT_SECONDS, USER_AGENTS
from backend.models.article import Article
from backend.scraper.base import BaseScraper

logger = logging.getLogger(__name__)


def _strip_html(raw: str) -> str:
    if not raw:
        return ""
    soup = BeautifulSoup(raw, "html.parser")
    return soup.get_text(separator=" ", strip=True)


class RssScraper(BaseScraper):
    """
    RSS/Atom 源抓取器

    使用 feedparser 解析标准 RSS 和 Atom 格式的 feed。

    Attributes:
        feed_url: RSS feed 的 URL 地址
    """

    def __init__(self, name: str, feed_url: str, weight: float = 0.8) -> None:
        """
        初始化 RSS 抓取器

        Args:
            name: 来源名称
            feed_url: RSS feed URL
            weight: 来源权重
        """
        super().__init__(name, weight)
        self.feed_url = feed_url

    async def scrape(self) -> list[Article]:
        """
        抓取并解析 RSS feed

        Returns:
            文章列表

        Raises:
            httpx.RequestError: 网络请求失败
            feedparser.ParseError: feed 解析失败
        """
        logger.info("开始抓取 RSS: %s (%s)", self.name, self.feed_url)

        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
                headers = {"User-Agent": USER_AGENTS[0]}
                response = await client.get(self.feed_url, headers=headers, follow_redirects=True)
                response.raise_for_status()
                raw_xml = response.text
        except httpx.RequestError as e:
            logger.error("RSS 请求失败 [%s]: %s", self.name, e)
            return []

        try:
            feed = feedparser.parse(raw_xml)
        except Exception as e:
            logger.error("RSS 解析失败 [%s]: %s", self.name, e)
            return []

        if feed.bozo and not feed.entries:
            logger.warning("RSS 解析异常 [%s]: %s", self.name, feed.bozo_exception)
            return []

        articles: list[Article] = []
        for entry in feed.entries:
            try:
                article = self._entry_to_article(entry)
                articles.append(article)
            except Exception as e:
                logger.warning("跳过无效条目 [%s]: %s", self.name, e)
                continue

        logger.info("RSS 抓取完成 [%s]: 获取 %d 篇", self.name, len(articles))
        return articles

    def _entry_to_article(self, entry: feedparser.FeedParserDict) -> Article:
        """
        将 feedparser 条目转换为 Article 对象

        Args:
            entry: feedparser 条目对象

        Returns:
            Article 对象
        """
        title = entry.get("title", "").strip()
        url = entry.get("link", "").strip()

        # 优先使用 summary，其次 description
        raw_summary = ""
        if hasattr(entry, "summary") and entry.summary:
            raw_summary = entry.summary
        elif hasattr(entry, "description") and entry.description:
            raw_summary = entry.description

        summary = self._make_summary(_strip_html(raw_summary))

        # 解析发布时间
        published_at = None
        pub_time = None
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            pub_time = entry.published_parsed
        elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
            pub_time = entry.updated_parsed

        if pub_time:
            try:
                published_at = datetime(
                    pub_time.tm_year,
                    pub_time.tm_mon,
                    pub_time.tm_mday,
                    pub_time.tm_hour,
                    pub_time.tm_min,
                    pub_time.tm_sec,
                    tzinfo=timezone.utc,
                )
            except (ValueError, AttributeError):
                published_at = None

        # 提取标签
        tags: list[str] = []
        if hasattr(entry, "tags") and entry.tags:
            tags = [t.get("term", "") for t in entry.tags if t.get("term")][:5]

        return Article(
            title=title,
            url=url,
            source=self.name,
            summary=summary,
            published_at=published_at,
            hot_score=50.0 * self.weight,  # RSS 源默认中等热度
            tags=tags,
        )
