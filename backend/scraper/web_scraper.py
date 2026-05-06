"""
网页爬虫模块

使用 httpx + BeautifulSoup 抓取静态网页中的 AI 新闻文章。
适用于不支持 RSS 或 API 的站点。
"""

import asyncio
import logging
import random
import re
from datetime import datetime, timezone

import httpx
from bs4 import BeautifulSoup

from backend.config import (
    MAX_RETRIES,
    REQUEST_MAX_DELAY_SECONDS,
    REQUEST_MIN_DELAY_SECONDS,
    REQUEST_TIMEOUT_SECONDS,
    USER_AGENTS,
)
from backend.models.article import Article
from backend.scraper.base import BaseScraper

logger = logging.getLogger(__name__)


class WebScraper(BaseScraper):
    """
    通用网页爬虫

    通过解析 HTML 页面提取新闻文章列表。

    Attributes:
        page_url: 目标页面 URL
        article_selector: 文章容器的 CSS 选择器
        title_selector: 标题元素的 CSS 选择器（相对于 article_selector）
        link_selector: 链接元素的 CSS 选择器
        summary_selector: 摘要元素的 CSS 选择器
    """

    def __init__(
        self,
        name: str,
        page_url: str,
        article_selector: str = "article, .post, .entry, .item",
        title_selector: str = "h1 a, h2 a, h3 a, .title a",
        link_selector: str = "a[href]",
        summary_selector: str = ".summary, .excerpt, .description, p",
        weight: float = 0.8,
    ) -> None:
        """
        初始化网页爬虫

        Args:
            name: 来源名称
            page_url: 页面 URL
            article_selector: 文章容器 CSS 选择器
            title_selector: 标题 CSS 选择器
            link_selector: 链接 CSS 选择器
            summary_selector: 摘要 CSS 选择器
            weight: 来源权重
        """
        super().__init__(name, weight)
        self.page_url = page_url
        self.article_selector = article_selector
        self.title_selector = title_selector
        self.link_selector = link_selector
        self.summary_selector = summary_selector

    async def scrape(self) -> list[Article]:
        """
        抓取并解析目标网页

        Returns:
            文章列表
        """
        logger.info("开始抓取网页: %s (%s)", self.name, self.page_url)

        html = await self._fetch_with_retry()
        if not html:
            return []

        articles = self._parse_html(html)
        logger.info("网页抓取完成 [%s]: 获取 %d 篇", self.name, len(articles))
        return articles

    async def _fetch_with_retry(self) -> str | None:
        """
        带重试机制的网页抓取

        Returns:
            HTML 文本，失败返回 None
        """
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                delay = random.uniform(REQUEST_MIN_DELAY_SECONDS, REQUEST_MAX_DELAY_SECONDS)
                await asyncio.sleep(delay)

                user_agent = random.choice(USER_AGENTS)
                async with httpx.AsyncClient(
                    timeout=REQUEST_TIMEOUT_SECONDS,
                    follow_redirects=True,
                ) as client:
                    headers = {
                        "User-Agent": user_agent,
                        "Accept": "text/html,application/xhtml+xml",
                        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                    }
                    response = await client.get(self.page_url, headers=headers)

                    if response.status_code == 429:
                        wait = 10
                        logger.warning("触发限流 [%s]，等待 %ds", self.name, wait)
                        await asyncio.sleep(wait)
                        continue

                    response.raise_for_status()
                    return response.text

            except httpx.RequestError as e:
                logger.warning("请求失败 [%s] (尝试 %d/%d): %s", self.name, attempt, MAX_RETRIES, e)
                if attempt < MAX_RETRIES:
                    await asyncio.sleep(attempt * 2)
                continue

        logger.error("抓取失败 [%s]: 已达最大重试次数 %d", self.name, MAX_RETRIES)
        return None

    def _parse_html(self, html: str) -> list[Article]:
        """
        解析 HTML 提取文章

        Args:
            html: 网页 HTML 文本

        Returns:
            文章列表
        """
        soup = BeautifulSoup(html, "html.parser")
        articles: list[Article] = []

        # 尝试多种选择器查找文章容器
        containers = soup.select(self.article_selector)
        if not containers:
            # 兜底：找所有包含链接的区块
            containers = soup.find_all(["div", "li", "section"], class_=re.compile(r"(post|article|item|news|card)", re.I))
        if not containers:
            containers = soup.find_all(["div", "li"], recursive=True)[:50]

        for container in containers:
            try:
                article = self._extract_article(container)
                if article and article.title and article.url:
                    articles.append(article)
            except Exception as e:
                logger.debug("解析条目失败: %s", e)
                continue

        return articles

    def _extract_article(self, container) -> Article | None:
        """
        从 HTML 容器中提取单篇文章

        Args:
            container: BeautifulSoup 标签对象

        Returns:
            Article 对象，提取失败返回 None
        """
        # 提取标题
        title_tag = container.select_one(self.title_selector)
        if not title_tag:
            # 兜底：找任意 <a> 文本
            title_tag = container.find("a")

        if not title_tag:
            return None

        title = title_tag.get_text(strip=True)
        if not title or len(title) < 4:
            return None

        # 提取链接
        href = title_tag.get("href") or ""
        if href and not href.startswith("http"):
            # 补全相对链接
            from urllib.parse import urljoin
            href = urljoin(self.page_url, href)

        # 提取摘要
        summary_text = ""
        summary_tag = container.select_one(self.summary_selector)
        if summary_tag:
            summary_text = summary_tag.get_text(strip=True)
        if not summary_text:
            # 兜底：取容器内第一段
            p_tag = container.find("p")
            if p_tag:
                summary_text = p_tag.get_text(strip=True)

        summary = self._make_summary(summary_text)

        return Article(
            title=title,
            url=href,
            source=self.name,
            summary=summary,
            hot_score=50.0 * self.weight,
        )
