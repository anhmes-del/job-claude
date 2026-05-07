from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.models.evidence import Evidence
from app.models.user import User
from app.schemas.evidence import (
    AchievementOut,
    EvidenceDetailOut,
    EvidenceIn,
    EvidenceOut,
    SearchIn,
)
from app.services.ai.embeddings import embed_text
from app.services.parsers.dispatch import parse_file
from app.services.evidence_pipeline import ingest_text, semantic_search

router = APIRouter(prefix="/evidence", tags=["evidence"])


@router.get("", response_model=list[EvidenceOut])
def list_evidence(
    db: Session = Depends(get_db), _: User = Depends(get_current_user)
) -> list[EvidenceOut]:
    rows = db.query(Evidence).order_by(Evidence.created_at.desc()).all()
    return [EvidenceOut.model_validate(r) for r in rows]


@router.get("/{eid}", response_model=EvidenceDetailOut)
def get_evidence(eid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    e = db.get(Evidence, eid)
    if not e:
        raise HTTPException(404, "not found")
    return EvidenceDetailOut(
        **EvidenceOut.model_validate(e).model_dump(),
        raw_text=e.raw_text,
        achievements=[AchievementOut.model_validate(a) for a in e.achievements],
    )


@router.post("", response_model=EvidenceDetailOut)
def create_evidence(
    payload: EvidenceIn,
    bg: BackgroundTasks,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    e = ingest_text(
        db,
        title=payload.title,
        text=payload.raw_text,
        source=payload.source,
        project=payload.project,
        role=payload.role,
        tags=payload.tags,
        meta=payload.meta,
    )
    bg.add_task(_post_ingest_embed, e.id)
    return EvidenceDetailOut(
        **EvidenceOut.model_validate(e).model_dump(),
        raw_text=e.raw_text,
        achievements=[AchievementOut.model_validate(a) for a in e.achievements],
    )


@router.post("/upload", response_model=EvidenceDetailOut)
async def upload_evidence(
    bg: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(""),
    project: str = Form(""),
    role: str = Form(""),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    storage = Path(settings.storage_dir) / "evidence"
    storage.mkdir(parents=True, exist_ok=True)
    fname = f"{uuid.uuid4().hex}_{file.filename}"
    fpath = storage / fname
    with fpath.open("wb") as fh:
        shutil.copyfileobj(file.file, fh)

    text = parse_file(fpath, mime=file.content_type or "")
    e = ingest_text(
        db,
        title=title or (file.filename or fname),
        text=text,
        source="upload",
        project=project or None,
        role=role or None,
        tags=[],
        meta={"original_filename": file.filename, "mime": file.content_type},
        file_path=str(fpath),
        mime_type=file.content_type or "",
    )
    bg.add_task(_post_ingest_embed, e.id)
    return EvidenceDetailOut(
        **EvidenceOut.model_validate(e).model_dump(),
        raw_text=e.raw_text,
        achievements=[AchievementOut.model_validate(a) for a in e.achievements],
    )


@router.post("/search")
def search(
    payload: SearchIn,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    results = semantic_search(db, payload.query, limit=payload.limit)
    return {"query": payload.query, "results": results}


@router.delete("/{eid}", status_code=204)
def delete_evidence(eid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    e = db.get(Evidence, eid)
    if not e:
        raise HTTPException(404, "not found")
    db.delete(e)
    db.commit()


def _post_ingest_embed(eid: int) -> None:
    from app.db.session import SessionLocal
    from app.models.evidence import EvidenceChunk
    db = SessionLocal()
    try:
        chunks = db.query(EvidenceChunk).filter(EvidenceChunk.evidence_id == eid).all()
        for c in chunks:
            if c.embedding is None and c.content:
                c.embedding = embed_text(c.content)
        db.commit()
    finally:
        db.close()
