from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.achievement_categories import CATEGORY_TARGETS
from app.models.application import Application
from app.models.evidence import Achievement
from app.models.fit_score import FitScore
from app.models.job import Job
from app.models.salary import SalaryRecord
from app.models.star import StarStory
from app.models.user import User
from app.schemas.dashboard import CountByStage, DashboardOut

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardOut)
def overview(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> DashboardOut:
    pipeline_rows = (
        db.query(Application.stage, func.count(Application.id))
        .filter(Application.user_id == user.id)
        .group_by(Application.stage)
        .all()
    )
    pipeline = [CountByStage(stage=s, count=c) for s, c in pipeline_rows]

    avg_fit = (
        db.query(func.avg(FitScore.score)).filter(FitScore.user_id == user.id).scalar() or 0.0
    )

    top_rows = (
        db.query(FitScore, Job)
        .join(Job, Job.id == FitScore.job_id)
        .filter(FitScore.user_id == user.id)
        .order_by(FitScore.score.desc())
        .limit(5)
        .all()
    )
    top_jobs = [
        {
            "job_id": j.id,
            "title": j.title,
            "company": j.company_name,
            "country": j.country,
            "score": float(fs.score),
            "url": j.url,
        }
        for fs, j in top_rows
    ]

    cov: dict[str, float] = {}
    cat_counts = dict(
        db.query(Achievement.category, func.count(Achievement.id))
        .group_by(Achievement.category)
        .all()
    )
    for cat, target in CATEGORY_TARGETS.items():
        have = float(cat_counts.get(cat, 0))
        cov[cat] = round(min(have / target, 1.0), 3)

    salary_trend_rows = (
        db.query(SalaryRecord.country, func.avg(SalaryRecord.p50))
        .group_by(SalaryRecord.country)
        .all()
    )
    salary_trend = [
        {"country": c, "median_usd": float(p)} for c, p in salary_trend_rows if p is not None
    ]

    star_count = db.query(func.count(StarStory.id)).filter(StarStory.user_id == user.id).scalar() or 0
    interview_readiness = round(min(star_count / 10.0, 1.0), 3)

    leadership_rows = (
        db.query(Achievement)
        .filter(Achievement.category.in_(["leadership", "dispute", "risk"]))
        .order_by(Achievement.weight.desc())
        .limit(6)
        .all()
    )
    leadership_portfolio = [
        {"title": a.title, "category": a.category, "impact": a.impact, "weight": a.weight}
        for a in leadership_rows
    ]

    application_count = db.query(func.count(Application.id)).filter(Application.user_id == user.id).scalar() or 0
    cutoff = datetime.now(timezone.utc) - timedelta(days=7)
    new_jobs_7d = db.query(func.count(Job.id)).filter(Job.created_at >= cutoff).scalar() or 0

    return DashboardOut(
        pipeline=pipeline,
        avg_fit=float(avg_fit),
        top_jobs=top_jobs,
        evidence_coverage=cov,
        salary_trend=salary_trend,
        interview_readiness=interview_readiness,
        leadership_portfolio=leadership_portfolio,
        application_count=int(application_count),
        new_jobs_7d=int(new_jobs_7d),
    )
