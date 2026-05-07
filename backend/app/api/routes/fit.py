from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.fit_score import FitScore
from app.models.job import Job
from app.models.user import User
from app.schemas.fit import FitRequest, FitScoreOut
from app.services.fit.scorer import score_job

router = APIRouter(prefix="/fit", tags=["fit"])


@router.post("/score", response_model=FitScoreOut)
def score(payload: FitRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = db.get(Job, payload.job_id)
    if not job:
        raise HTTPException(404, "job not found")
    res = score_job(db, job, user)
    fs = FitScore(
        job_id=job.id,
        user_id=user.id,
        score=res.score,
        breakdown=res.breakdown,
        explanation=res.explanation,
    )
    # upsert: keep latest per (user, job)
    existing = (
        db.query(FitScore)
        .filter(FitScore.job_id == job.id, FitScore.user_id == user.id)
        .one_or_none()
    )
    if existing:
        existing.score = res.score
        existing.breakdown = res.breakdown
        existing.explanation = res.explanation
        fs = existing
    else:
        db.add(fs)
    db.commit()
    db.refresh(fs)
    return FitScoreOut.model_validate(fs)


@router.get("/job/{jid}", response_model=FitScoreOut)
def get_score(jid: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    fs = (
        db.query(FitScore)
        .filter(FitScore.job_id == jid, FitScore.user_id == user.id)
        .one_or_none()
    )
    if not fs:
        raise HTTPException(404, "no score yet")
    return FitScoreOut.model_validate(fs)


@router.get("/top", response_model=list[FitScoreOut])
def top(db: Session = Depends(get_db), user: User = Depends(get_current_user), limit: int = 10):
    rows = (
        db.query(FitScore)
        .filter(FitScore.user_id == user.id)
        .order_by(FitScore.score.desc())
        .limit(limit)
        .all()
    )
    return [FitScoreOut.model_validate(r) for r in rows]
