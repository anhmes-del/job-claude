from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.job import Job
from app.models.user import User
from app.schemas.job import JobIn, JobOut, JobSearchIn, ScrapeIn
from app.services.scrapers.dispatch import run_scrapers

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=list[JobOut])
def list_jobs(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
    limit: int = 100,
    offset: int = 0,
):
    rows = (
        db.query(Job).order_by(Job.posted_at.desc().nulls_last(), Job.created_at.desc())
        .offset(offset).limit(limit).all()
    )
    return [JobOut.model_validate(r) for r in rows]


@router.post("/search", response_model=list[JobOut])
def search_jobs(payload: JobSearchIn, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    q = select(Job)
    if payload.role:
        q = q.where(or_(Job.title.ilike(f"%{payload.role}%"), Job.role_family.ilike(f"%{payload.role}%")))
    if payload.country:
        q = q.where(Job.country == payload.country)
    if payload.company:
        q = q.where(Job.company_name.ilike(f"%{payload.company}%"))
    if payload.remote is not None:
        q = q.where(Job.remote.is_(payload.remote))
    if payload.contract_type:
        q = q.where(Job.contract_type == payload.contract_type)
    if payload.salary_min is not None:
        q = q.where(Job.salary_max >= payload.salary_min)
    if payload.keyword:
        kw = f"%{payload.keyword}%"
        q = q.where(or_(Job.description.ilike(kw), Job.title.ilike(kw)))
    q = q.order_by(Job.posted_at.desc().nulls_last(), Job.created_at.desc())
    q = q.limit(payload.limit).offset(payload.offset)
    rows = list(db.scalars(q).all())
    return [JobOut.model_validate(r) for r in rows]


@router.post("", response_model=JobOut)
def create_job(payload: JobIn, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    j = Job(**payload.model_dump())
    db.add(j)
    db.commit()
    db.refresh(j)
    return JobOut.model_validate(j)


@router.get("/{jid}", response_model=JobOut)
def get_job(jid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    j = db.get(Job, jid)
    if not j:
        raise HTTPException(404, "not found")
    return JobOut.model_validate(j)


@router.delete("/{jid}", status_code=204)
def delete_job(jid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    j = db.get(Job, jid)
    if not j:
        raise HTTPException(404, "not found")
    db.delete(j)
    db.commit()


@router.post("/scrape")
def scrape(payload: ScrapeIn, bg: BackgroundTasks, _: User = Depends(get_current_user)):
    bg.add_task(run_scrapers, payload.sources, payload.role, payload.countries, payload.max_per_source)
    return {"status": "queued", "sources": payload.sources}
