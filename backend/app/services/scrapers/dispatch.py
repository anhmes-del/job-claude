from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.logging import logger
from app.db.session import SessionLocal
from app.models.job import Job
from app.services.scrapers.base import BaseScraper
from app.services.scrapers.careerbuilder import CareerBuilderScraper
from app.services.scrapers.company_pages import CompanyPagesScraper
from app.services.scrapers.linkedin import LinkedInScraper
from app.services.scrapers.topcv import TopCVScraper
from app.services.scrapers.vietnamworks import VietnamWorksScraper

REGISTRY: dict[str, type[BaseScraper]] = {
    "linkedin": LinkedInScraper,
    "vietnamworks": VietnamWorksScraper,
    "topcv": TopCVScraper,
    "careerbuilder": CareerBuilderScraper,
    "company_pages": CompanyPagesScraper,
}


def _upsert(db: Session, item: dict) -> None:
    existing = (
        db.query(Job)
        .filter(Job.source == item["source"], Job.external_id == item["external_id"])
        .one_or_none()
    )
    if existing:
        for k in ("title", "company_name", "country", "location", "url", "description"):
            if item.get(k):
                setattr(existing, k, item[k])
        existing.raw = {**(existing.raw or {}), **(item.get("raw") or {})}
    else:
        db.add(
            Job(
                source=item["source"],
                external_id=item["external_id"],
                title=item.get("title", ""),
                company_name=item.get("company_name", ""),
                country=item.get("country"),
                location=item.get("location"),
                role_family=item.get("role_family"),
                seniority=item.get("seniority"),
                contract_type=item.get("contract_type"),
                remote=bool(item.get("remote", False)),
                description=item.get("description", ""),
                requirements=item.get("requirements", []),
                responsibilities=item.get("responsibilities", []),
                keywords=item.get("keywords", []),
                url=item.get("url"),
                posted_at=item.get("posted_at") or datetime.now(timezone.utc),
                raw=item.get("raw", {}),
            )
        )


def run_scrapers(
    sources: list[str], role: str, countries: list[str], max_per_source: int = 25
) -> dict[str, int]:
    summary: dict[str, int] = {}
    db = SessionLocal()
    try:
        for src in sources:
            cls = REGISTRY.get(src)
            if not cls:
                logger.warning("unknown scraper source: {}", src)
                continue
            scraper = cls()
            count = 0
            for country in countries:
                try:
                    items = scraper.search(role=role, country=country, max_results=max_per_source)
                except Exception as e:
                    logger.warning("scraper {} {} failed: {}", src, country, e)
                    items = []
                for it in items:
                    if not it.get("title") or not it.get("external_id"):
                        continue
                    _upsert(db, it)
                    count += 1
            db.commit()
            summary[src] = count
            logger.info("scraped {}: {} items", src, count)
    finally:
        db.close()
    return summary
