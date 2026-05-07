from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.job import Job
from app.models.star import StarStory
from app.models.user import User
from app.schemas.interview import StarOut, StarRequest
from app.services.interview.star import generate_star

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/star", response_model=StarOut)
def make_star(payload: StarRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = db.get(Job, payload.job_id) if payload.job_id else None
    s = generate_star(db, user=user, theme=payload.theme, job=job, language=payload.language)
    db.add(s)
    db.commit()
    db.refresh(s)
    return StarOut.model_validate(s)


@router.get("", response_model=list[StarOut])
def list_stars(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = (
        db.query(StarStory)
        .filter(StarStory.user_id == user.id)
        .order_by(StarStory.created_at.desc())
        .all()
    )
    return [StarOut.model_validate(r) for r in rows]
