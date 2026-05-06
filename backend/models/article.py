"""
文章数据模型模块

定义统一的文章数据模型，用于存储和传递抓取到的新闻文章。
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


class Article(BaseModel):
    """
    新闻文章数据模型

    Attributes:
        id: 唯一标识符（自动生成 UUID）
        title: 文章标题
        url: 原文链接（唯一）
        source: 来源名称，如 "The Verge", "HackerNews", "机器之心"
        summary: 摘要内容（截取前 200 字符）
        published_at: 原始发布时间
        fetched_at: 抓取时间
        hot_score: 热度评分（0-100），根据来源权重和时间衰减计算
        tags: 标签列表，如 ["OpenAI", "GPT", "Agent"]
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    url: str
    source: str
    summary: str = ""
    published_at: Optional[datetime] = None
    fetched_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    hot_score: float = 0.0
    tags: list[str] = Field(default_factory=list)

    def __hash__(self) -> int:
        """基于 URL 进行哈希去重"""
        return hash(self.url)

    def __eq__(self, other: object) -> bool:
        """基于 URL 判断文章是否相同"""
        if not isinstance(other, Article):
            return NotImplemented
        return self.url == other.url
