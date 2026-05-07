from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.job import Job
from app.models.resume import GeneratedDocument
from app.models.user import User
from app.schemas.resume import GeneratedDocOut, GenerateRequest
from app.services.resume.generator import generate_document

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/generate", response_model=GeneratedDocOut)
def generate(payload: GenerateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.kind not in {"resume", "cover_letter", "pitch", "linkedin"}:
        raise HTTPException(400, "unsupported kind")
    job = None
    if payload.job_id:
        job = db.get(Job, payload.job_id)
        if not job:
            raise HTTPException(404, "job not found")
    md, html, title = generate_document(
        db,
        user=user,
        kind=payload.kind,
        job=job,
        target_role=payload.target_role,
        tone=payload.tone,
        language=payload.language,
    )
    doc = GeneratedDocument(
        user_id=user.id,
        job_id=job.id if job else None,
        kind=payload.kind,
        title=title,
        content_md=md,
        content_html=html,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return GeneratedDocOut.model_validate(doc)


@router.get("", response_model=list[GeneratedDocOut])
def list_docs(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = (
        db.query(GeneratedDocument)
        .filter(GeneratedDocument.user_id == user.id)
        .order_by(GeneratedDocument.created_at.desc())
        .all()
    )
    return [GeneratedDocOut.model_validate(r) for r in rows]


@router.get("/{did}", response_model=GeneratedDocOut)
def get_doc(did: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    d = db.get(GeneratedDocument, did)
    if not d or d.user_id != user.id:
        raise HTTPException(404, "not found")
    return GeneratedDocOut.model_validate(d)
