"""Fit Engine — weighted evidence scoring for a wind-EPC professional.

The score is a 0–100 number computed from how strongly the user's evidence covers
the keyword/skill demands of a job, weighted by domain importance, with a small
contribution from semantic similarity (when embeddings are available).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.evidence import Achievement, EvidenceChunk
from app.models.job import Job
from app.models.user import User
from app.services.ai.embeddings import cosine, embed_text

# Weights are deliberately tilted toward construction-execution evidence.
DOMAIN_WEIGHTS: dict[str, float] = {
    "epc": 1.6,
    "foundation": 1.6,
    "anchor bolt": 1.6,
    "claim": 1.4,
    "cod": 1.4,
    "qaqc": 1.4,
    "hse": 1.3,
    "stakeholder": 1.4,
    "board": 1.2,
    "oem": 1.4,
    "tower": 1.3,
    "commissioning": 1.3,
    "owner engineer": 1.3,
    "schedule": 1.2,
    "wind": 1.5,
    "site manager": 1.6,
    "construction manager": 1.5,
    "project manager": 1.4,
    "qaqc manager": 1.3,
    "o&m": 1.2,
}

# Mapping from achievement category to a multiplicative bonus on a job's score.
CATEGORY_BONUS: dict[str, float] = {
    "dispute": 0.06,
    "leadership": 0.06,
    "cost_saving": 0.05,
    "delay": 0.04,
    "risk": 0.05,
    "achievement": 0.03,
}


@dataclass
class FitResult:
    score: float
    breakdown: dict[str, Any]
    explanation: str


_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9&\-]+")


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text or "")]


def _phrase_in(text: str, phrase: str) -> bool:
    return phrase in (text or "").lower()


def _job_signals(job: Job) -> dict[str, float]:
    blob = " ".join(
        [
            job.title or "",
            job.description or "",
            " ".join(job.requirements or []),
            " ".join(job.responsibilities or []),
            " ".join(job.keywords or []),
        ]
    ).lower()
    return {phrase: w for phrase, w in DOMAIN_WEIGHTS.items() if _phrase_in(blob, phrase)}


def _evidence_blob(db: Session) -> str:
    chunks = list(db.scalars(select(EvidenceChunk.content)).all())
    return " ".join(chunks).lower()


def score_job(db: Session, job: Job, _: User) -> FitResult:
    job_signals = _job_signals(job)
    if not job_signals:
        # nothing required matched — bare-minimum baseline so users see something
        job_signals = {kw.lower(): 1.0 for kw in (job.keywords or [])[:6]}

    blob = _evidence_blob(db)
    matched: dict[str, float] = {}
    missing: list[str] = []
    for phrase, weight in job_signals.items():
        if _phrase_in(blob, phrase):
            matched[phrase] = weight
        else:
            missing.append(phrase)

    coverage = (
        sum(matched.values()) / sum(job_signals.values()) if job_signals else 0.0
    )

    # Achievement boost (capped)
    cat_counts: dict[str, int] = {}
    for a in db.scalars(select(Achievement)).all():
        cat_counts[a.category] = cat_counts.get(a.category, 0) + 1
    boost = 0.0
    cat_breakdown: dict[str, float] = {}
    for cat, bonus in CATEGORY_BONUS.items():
        c = cat_counts.get(cat, 0)
        b = min(c, 5) * bonus
        cat_breakdown[cat] = round(b, 4)
        boost += b
    boost = min(boost, 0.30)

    # Semantic similarity (small signal — robust to missing embeddings)
    sem = 0.0
    try:
        job_text = " ".join([job.title or "", job.description or ""])[:2000]
        if job_text.strip():
            j_emb = embed_text(job_text)
            sims: list[float] = []
            sample = list(
                db.scalars(
                    select(EvidenceChunk).where(EvidenceChunk.embedding.is_not(None)).limit(40)
                ).all()
            )
            for c in sample:
                if c.embedding is not None:
                    sims.append(float(cosine(list(c.embedding), j_emb)))
            if sims:
                sims.sort(reverse=True)
                sem = float(sum(sims[:5]) / min(5, len(sims)))
    except Exception:
        sem = 0.0

    raw = (0.62 * float(coverage)) + (0.18 * float(sem)) + (0.20 * (float(boost) / 0.30 if boost else 0.0))
    score = max(0.0, min(100.0, round(raw * 100.0, 1)))
    matched = {k: float(v) for k, v in matched.items()}

    explanation_lines = [
        f"Coverage: {len(matched)}/{len(job_signals)} weighted phrases matched ({coverage:.0%}).",
        f"Strongest matches: {', '.join(list(matched)[:6]) or 'none'}.",
        f"Missing demands: {', '.join(missing[:6]) or 'none'}.",
        f"Achievement boost: +{boost:.2f} from {sum(min(cat_counts.get(c, 0), 5) for c in CATEGORY_BONUS)} weighted records.",
        f"Semantic similarity (top-5 mean): {sem:.2f}.",
    ]

    return FitResult(
        score=float(score),
        breakdown={
            "coverage": round(float(coverage), 3),
            "matched": matched,
            "missing": missing,
            "achievement_bonus": round(float(boost), 3),
            "achievement_categories": {k: float(v) for k, v in cat_breakdown.items()},
            "semantic": round(float(sem), 3),
            "weights_total": round(float(sum(job_signals.values())), 3),
        },
        explanation="\n".join(explanation_lines),
    )
