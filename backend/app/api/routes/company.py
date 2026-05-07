from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.company import Company
from app.models.user import User
from app.schemas.company import CompanyIn, CompanyOut
from app.services.company.intel import refresh_signals

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("", response_model=list[CompanyOut])
def list_companies(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.query(Company).order_by(Company.name).all()
    return [CompanyOut.model_validate(r) for r in rows]


@router.get("/{cid}", response_model=CompanyOut)
def get_company(cid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    c = db.get(Company, cid)
    if not c:
        raise HTTPException(404, "not found")
    return CompanyOut.model_validate(c)


@router.post("", response_model=CompanyOut)
def create_company(payload: CompanyIn, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    c = Company(**payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return CompanyOut.model_validate(c)


@router.post("/{cid}/refresh", response_model=CompanyOut)
def refresh_company(cid: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    c = db.get(Company, cid)
    if not c:
        raise HTTPException(404, "not found")
    refresh_signals(db, c)
    db.commit()
    db.refresh(c)
    return CompanyOut.model_validate(c)
