"""
HackerNews API 抓取器模块

通过 HackerNews 官方 Firebase API 获取热门与最新列表中的 AI 相关文章。
"""

import asyncio
import logging
import re
from datetime import datetime, timezone

import httpx

from backend.config import AI_KEYWORDS, REQUEST_TIMEOUT_SECONDS
from backend.models.article import Article
from backend.scraper.base import BaseScraper

logger = logging.getLogger(__name__)


HN_BASE = "https://hacker-news.firebaseio.com/v0"
HN_TOP_STORIES = f"{HN_BASE}/topstories.json"
HN_NEW_STORIES = f"{HN_BASE}/newstories.json"
HN_ITEM = f"{HN_BASE}/item/{{item_id}}.json"

AI_PATTERN = re.compile(
    "|".join(re.escape(kw) for kw in AI_KEYWORDS),
    re.IGNORECASE,
)


class HackerNewsScraper(BaseScraper):
    """
    HackerNews API 抓取器

    合并 Top Stories 与 New Stories，按 ID 去重后并发拉取详情，
    过滤标题命中 AI 关键词的条目，并将 HN score 映射为 hot_score。
    """

    def __init__(
        self,
        top_n: int = 40,
        new_n: int = 40,
        max_detail_fetch: int = 55,
        concurrent: int = 16,
        weight: float = 0.85,
    ) -> None:
        super().__init__("HackerNews", weight)
        self.top_n = top_n
        self.new_n = new_n
        self.max_detail_fetch = max_detail_fetch
        self.concurrent = concurrent

    async def scrape(self) -> list[Article]:
        logger.info("开始抓取 HackerNews（Top + New）")

        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            try:
                top_resp, new_resp = await asyncio.gather(
                    client.get(HN_TOP_STORIES),
                    client.get(HN_NEW_STORIES),
                )
                top_resp.raise_for_status()
                new_resp.raise_for_status()
                top_ids: list[int] = top_resp.json()
                new_ids: list[int] = new_resp.json()
            except (httpx.RequestError, ValueError, TypeError) as e:
                logger.error("HN 列表请求失败: %s", e)
                return []

        merged_ids = self._merge_story_ids(top_ids, new_ids)
        if not merged_ids:
            return []

        articles = await self._fetch_items_batch(merged_ids)
        logger.info("HN 抓取完成: 获取 %d 篇（过滤后）", len(articles))
        return articles

    def _merge_story_ids(self, top_ids: list[int], new_ids: list[int]) -> list[int]:
        top_slice = top_ids[: self.top_n]
        new_slice = new_ids[: self.new_n]
        seen: set[int] = set()
        ordered: list[int] = []
        for sid in (*top_slice, *new_slice):
            if sid in seen:
                continue
            seen.add(sid)
            ordered.append(sid)
            if len(ordered) >= self.max_detail_fetch:
                break
        return ordered

    async def _fetch_items_batch(self, story_ids: list[int]) -> list[Article]:
        sem = asyncio.Semaphore(self.concurrent)
        articles: list[Article] = []

        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:

            async def fetch_one(item_id: int) -> Article | None:
                async with sem:
                    try:
                        resp = await client.get(HN_ITEM.format(item_id=item_id))
                        resp.raise_for_status()
                        item = resp.json()
                        if not item or item.get("type") != "story":
                            return None
                        return self._item_to_article(item)
                    except (httpx.RequestError, ValueError, TypeError) as e:
                        logger.warning("HN 条目 %s 获取失败: %s", item_id, e)
                        return None

            results = await asyncio.gather(*(fetch_one(i) for i in story_ids))
            for a in results:
                if a is not None:
                    articles.append(a)

        return articles

    def _tags_from_title(self, title: str) -> list[str]:
        found: list[str] = []
        lower = title.lower()
        for kw in AI_KEYWORDS:
            if kw.lower() in lower and kw not in found:
                found.append(kw)
            if len(found) >= 5:
                break
        return found

    def _item_to_article(self, item: dict) -> Article | None:
        title = (item.get("title") or "").strip()
        url = item.get("url") or f"https://news.ycombinator.com/item?id={item.get('id')}"

        if not title:
            return None

        if not AI_PATTERN.search(title):
            return None

        text = item.get("text") or ""
        summary = self._make_summary(text)

        published_at = None
        ts = item.get("time")
        if ts:
            published_at = datetime.fromtimestamp(int(ts), tz=timezone.utc)

        hn_score = int(item.get("score") or 0)
        hot_score = min(100.0, (hn_score / 500.0) * 100.0 * self.weight)

        tags = self._tags_from_title(title)

        return Article(
            title=title,
            url=url,
            source=self.name,
            summary=summary,
            published_at=published_at,
            hot_score=round(hot_score, 1),
            tags=tags,
        )
