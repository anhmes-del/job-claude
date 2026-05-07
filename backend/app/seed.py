"""Seeder — populates evidence, jobs, companies, salaries, STAR stories.

Run:
    python -m app.seed --email me@example.com --password change-me
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import typer

from app.core.logging import configure_logging, logger
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.company import Company
from app.models.job import Job
from app.models.salary import SalaryRecord
from app.models.user import User
from app.services.evidence_pipeline import ingest_text
from app.services.salary.benchmarks import build_seed_salary
from app.services.interview.star import THEMES
from app.models.star import StarStory

app = typer.Typer(no_args_is_help=False, add_completion=False)


def _load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _seed_dir() -> Path:
    here = Path(__file__).resolve().parents[2]
    return here / "seed"


@app.command()
def run(
    email: str = "anh@windsiteops.local",
    password: str = "wsmo-change-me",
    full_name: str = "Doan Thuy Anh",
):
    configure_logging()
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.email == email).one_or_none()
        if not u:
            u = User(email=email, password_hash=hash_password(password), full_name=full_name)
            db.add(u)
            db.commit()
            db.refresh(u)
            logger.info("created user {}", email)
        else:
            logger.info("user {} already exists", email)

        seed = _seed_dir()
        for c in _load_json(seed / "companies" / "sample.json"):
            if not db.query(Company).filter(Company.name == c["name"]).first():
                db.add(Company(**c))
        db.commit()

        # Evidence — 7 cases
        for ev in _load_json(seed / "evidence" / "cases.json"):
            existing = db.query(__import__("app.models", fromlist=["Evidence"]).Evidence).filter_by(title=ev["title"]).first()  # noqa: E501
            if existing:
                continue
            ingest_text(
                db,
                title=ev["title"],
                text=ev["raw_text"],
                source="seed",
                project=ev.get("project"),
                role=ev.get("role"),
                tags=ev.get("tags", []),
                meta={"seed": True},
            )
        logger.info("evidence seeded")

        # Jobs
        for j in _load_json(seed / "jobs" / "sample.json"):
            if (
                db.query(Job)
                .filter(Job.source == j["source"], Job.external_id == j["external_id"])
                .first()
            ):
                continue
            db.add(Job(**j))
        db.commit()
        logger.info("jobs seeded")

        # Salaries
        if not db.query(SalaryRecord).first():
            for row in build_seed_salary():
                db.add(SalaryRecord(**row))
            db.commit()
            logger.info("salary seeded")

        # STAR stories — one per theme for the user
        existing_themes = {
            t for (t,) in db.query(StarStory.theme).filter(StarStory.user_id == u.id).all()
        }
        for theme, base in THEMES.items():
            if theme in existing_themes:
                continue
            db.add(
                StarStory(
                    user_id=u.id,
                    theme=theme,
                    title=base["title"],
                    situation=base["situation"],
                    task=base["task"],
                    action=base["action"],
                    result=base["result"],
                    keywords=list(base["keywords"]),
                )
            )
        db.commit()
        logger.info("star stories seeded")
    finally:
        db.close()


if __name__ == "__main__":
    app()
