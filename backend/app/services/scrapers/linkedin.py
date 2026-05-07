from __future__ import annotations

import urllib.parse
from typing import Any

from app.core.logging import logger
from app.services.scrapers.base import BaseScraper

LI_GEO = {"VN": "104195383", "TH": "105072130", "PH": "103121230", "TW": "104187078", "AU": "101452733"}


class LinkedInScraper(BaseScraper):
    name = "linkedin"

    def search(self, role: str, country: str, max_results: int) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        geo = LI_GEO.get(country.upper(), LI_GEO["VN"])
        q = urllib.parse.urlencode({"keywords": role, "geoId": geo, "location": country})
        url = f"https://www.linkedin.com/jobs/search/?{q}"
        with self.browser() as ctx:
            if ctx is None:
                return out
            page = ctx.new_page()
            try:
                page.goto(url, timeout=45000)
                page.wait_for_timeout(2500)
                cards = page.query_selector_all("ul.jobs-search__results-list li")
                for el in cards[:max_results]:
                    try:
                        title = (el.query_selector("h3") or el.query_selector(".base-search-card__title"))
                        title = title.inner_text().strip() if title else ""
                        comp = el.query_selector(".base-search-card__subtitle")
                        company = comp.inner_text().strip() if comp else ""
                        loc = el.query_selector(".job-search-card__location")
                        loc_t = loc.inner_text().strip() if loc else ""
                        a = el.query_selector("a")
                        href = a.get_attribute("href") if a else ""
                        ext_id = (href or "").split("?")[0].rsplit("/", 1)[-1]
                        out.append(
                            self.normalise(
                                {
                                    "external_id": ext_id or f"li-{len(out)}",
                                    "title": title,
                                    "company_name": company,
                                    "country": country.upper(),
                                    "location": loc_t,
                                    "url": href,
                                    "description": title,
                                    "raw": {"li_card": True},
                                }
                            )
                        )
                    except Exception as e:
                        logger.debug("li card parse: {}", e)
            except Exception as e:
                logger.warning("linkedin search failed: {}", e)
            finally:
                page.close()
        return out
