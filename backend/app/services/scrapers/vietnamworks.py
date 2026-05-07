from __future__ import annotations

import urllib.parse
from typing import Any

from app.core.logging import logger
from app.services.scrapers.base import BaseScraper


class VietnamWorksScraper(BaseScraper):
    name = "vietnamworks"

    def search(self, role: str, country: str, max_results: int) -> list[dict[str, Any]]:
        if country.upper() != "VN":
            return []
        q = urllib.parse.quote_plus(role)
        url = f"https://www.vietnamworks.com/tim-viec-lam/{q}/"
        out: list[dict[str, Any]] = []
        with self.browser() as ctx:
            if ctx is None:
                return out
            page = ctx.new_page()
            try:
                page.goto(url, timeout=45000)
                page.wait_for_timeout(2500)
                cards = page.query_selector_all("[data-testid='view-job-item']")
                for el in cards[:max_results]:
                    try:
                        title_el = el.query_selector("[data-testid='job-title']")
                        comp_el = el.query_selector("[data-testid='company-name']")
                        a = el.query_selector("a")
                        href = a.get_attribute("href") if a else ""
                        title = title_el.inner_text().strip() if title_el else ""
                        comp = comp_el.inner_text().strip() if comp_el else ""
                        out.append(
                            self.normalise(
                                {
                                    "external_id": (href or "").rsplit("/", 1)[-1] or f"vnw-{len(out)}",
                                    "title": title,
                                    "company_name": comp,
                                    "country": "VN",
                                    "url": href,
                                    "description": title,
                                    "raw": {"vnw_card": True},
                                }
                            )
                        )
                    except Exception as e:
                        logger.debug("vnw card parse: {}", e)
            except Exception as e:
                logger.warning("vietnamworks search failed: {}", e)
            finally:
                page.close()
        return out
