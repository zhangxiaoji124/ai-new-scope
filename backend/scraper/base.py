"""
抽象抓取器基类模块

定义所有抓取器必须实现的接口。
"""

import logging
from abc import ABC, abstractmethod
from typing import Optional

from backend.models.article import Article

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """
    抓取器抽象基类

    所有具体抓取器（RSS、API、Web）都应继承此类并实现 scrape() 方法。

    Attributes:
        name: 抓取器名称，对应数据来源名称
        weight: 来源权重（0-1），用于热度计算
    """

    def __init__(self, name: str, weight: float = 0.8) -> None:
        """
        初始化抓取器

        Args:
            name: 来源名称
            weight: 来源权重，默认 0.8
        """
        self.name = name
        self.weight = weight

    @abstractmethod
    async def scrape(self) -> list[Article]:
        """
        执行抓取操作

        子类必须实现此方法，返回 Article 对象的列表。

        Returns:
            抓取到的文章列表（可能为空）
        """
        ...

    def _make_summary(self, text: str, max_chars: int = 200) -> str:
        """
        截取摘要文本

        Args:
            text: 原始文本
            max_chars: 最大字符数，默认 200

        Returns:
            截取后的摘要文本
        """
        if not text:
            return ""
        return text.strip()[:max_chars].rsplit(" ", 1)[0] if len(text) > max_chars else text.strip()
