from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.application import Application
from app.models.user import User
from app.schemas.application import ApplicationIn, ApplicationOut, ApplicationUpdate

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=list[ApplicationOut])
def list_apps(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = (
        db.query(Application)
        .filter(Application.user_id == user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )
    return [ApplicationOut.model_validate(r) for r in rows]


@router.post("", response_model=ApplicationOut)
def create_app(payload: ApplicationIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = Application(
        user_id=user.id,
        job_id=payload.job_id,
        stage=payload.stage,
        notes=payload.notes,
        next_action=payload.next_action,
        next_action_at=payload.next_action_at,
        timeline=[{"at": datetime.now(timezone.utc).isoformat(), "stage": payload.stage}],
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return ApplicationOut.model_validate(a)


@router.patch("/{aid}", response_model=ApplicationOut)
def update_app(aid: int, payload: ApplicationUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.get(Application, aid)
    if not a or a.user_id != user.id:
        raise HTTPException(404, "not found")
    if payload.stage and payload.stage != a.stage:
        a.stage = payload.stage
        a.timeline = (a.timeline or []) + [
            {"at": datetime.now(timezone.utc).isoformat(), "stage": payload.stage}
        ]
    if payload.notes is not None:
        a.notes = payload.notes
    if payload.next_action is not None:
        a.next_action = payload.next_action
    if payload.next_action_at is not None:
        a.next_action_at = payload.next_action_at
    db.commit()
    db.refresh(a)
    return ApplicationOut.model_validate(a)


@router.delete("/{aid}", status_code=204)
def delete_app(aid: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    a = db.get(Application, aid)
    if not a or a.user_id != user.id:
        raise HTTPException(404, "not found")
    db.delete(a)
    db.commit()
