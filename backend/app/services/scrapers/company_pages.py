from __future__ import annotations

from typing import Any

from app.core.logging import logger
from app.services.scrapers.base import BaseScraper

COMPANY_CAREER_PAGES = [
    ("Vestas", "https://careers.vestas.com/search/?q="),
    ("Siemens Gamesa", "https://jobs.siemens-energy.com/search/?q="),
    ("GE Vernova", "https://jobs.gecareers.com/global/en/search-results?keywords="),
    ("Goldwind", "https://www.goldwind.com/en/career/"),
    ("EDF Renewables", "https://careers.edfrenewables.com/jobs?search="),
    ("Equinor", "https://careers.equinor.com/jobs?search="),
    ("CIP", "https://copenhageninfrastructurepartners.com/career/"),
]


class CompanyPagesScraper(BaseScraper):
    name = "company_pages"

    def search(self, role: str, country: str, max_results: int) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        with self.browser() as ctx:
            if ctx is None:
                return out
            page = ctx.new_page()
            for company, base in COMPANY_CAREER_PAGES:
                if len(out) >= max_results:
                    break
                try:
                    page.goto(base + role.replace(" ", "+"), timeout=30000)
                    page.wait_for_timeout(1500)
                    title = page.title() or company
                    out.append(
                        self.normalise(
                            {
                                "external_id": f"{company}-{role}".lower().replace(" ", "-"),
                                "title": f"{role} — {company}",
                                "company_name": company,
                                "country": country.upper(),
                                "url": page.url,
                                "description": title,
                                "raw": {"page_title": title},
                            }
                        )
                    )
                except Exception as e:
                    logger.debug("{} career page: {}", company, e)
            page.close()
        return out[:max_results]
