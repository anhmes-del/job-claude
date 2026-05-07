from __future__ import annotations

import urllib.parse
from typing import Any

from app.core.logging import logger
from app.services.scrapers.base import BaseScraper


class CareerBuilderScraper(BaseScraper):
    name = "careerbuilder"

    def search(self, role: str, country: str, max_results: int) -> list[dict[str, Any]]:
        if country.upper() != "VN":
            return []
        q = urllib.parse.quote_plus(role)
        url = f"https://careerbuilder.vn/viec-lam/{q}-k-vi.html"
        out: list[dict[str, Any]] = []
        with self.browser() as ctx:
            if ctx is None:
                return out
            page = ctx.new_page()
            try:
                page.goto(url, timeout=45000)
                page.wait_for_timeout(2500)
                cards = page.query_selector_all(".job-item")
                for el in cards[:max_results]:
                    try:
                        title_el = el.query_selector(".job_link, h3 a")
                        comp_el = el.query_selector(".company a, .job-company")
                        href = title_el.get_attribute("href") if title_el else ""
                        title = title_el.inner_text().strip() if title_el else ""
                        comp = comp_el.inner_text().strip() if comp_el else ""
                        out.append(
                            self.normalise(
                                {
                                    "external_id": (href or "").rsplit("/", 1)[-1].split(".")[0] or f"cb-{len(out)}",
                                    "title": title,
                                    "company_name": comp,
                                    "country": "VN",
                                    "url": href,
                                    "description": title,
                                    "raw": {"cb_card": True},
                                }
                            )
                        )
                    except Exception as e:
                        logger.debug("cb card parse: {}", e)
            except Exception as e:
                logger.warning("careerbuilder search failed: {}", e)
            finally:
                page.close()
        return out
