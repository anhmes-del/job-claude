from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import Any

from app.core.config import settings
from app.core.logging import logger


class BaseScraper(ABC):
    name: str = "base"

    def __init__(self, headless: bool | None = None) -> None:
        self.headless = settings.scraper_headless if headless is None else headless
        self.user_agent = settings.scraper_user_agent

    @contextmanager
    def browser(self):
        try:
            from playwright.sync_api import sync_playwright
        except Exception as e:  # pragma: no cover
            logger.warning("playwright unavailable: {}", e)
            yield None
            return
        with sync_playwright() as pw:
            br = pw.chromium.launch(headless=self.headless)
            ctx = br.new_context(user_agent=self.user_agent, viewport={"width": 1280, "height": 900})
            try:
                yield ctx
            finally:
                ctx.close()
                br.close()

    @abstractmethod
    def search(self, role: str, country: str, max_results: int) -> list[dict[str, Any]]:
        ...

    def normalise(self, item: dict[str, Any]) -> dict[str, Any]:
        item.setdefault("source", self.name)
        item.setdefault("requirements", [])
        item.setdefault("responsibilities", [])
        item.setdefault("keywords", [])
        item.setdefault("remote", False)
        return item
