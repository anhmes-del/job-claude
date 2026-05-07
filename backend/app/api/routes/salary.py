from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.salary import SalaryRecord
from app.models.user import User
from app.schemas.salary import SalaryOut, SalaryQuery

router = APIRouter(prefix="/salary", tags=["salary"])


@router.get("", response_model=list[SalaryOut])
def list_salary(
    role_family: str | None = None,
    seniority: str | None = None,
    country: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(SalaryRecord)
    if role_family:
        q = q.filter(SalaryRecord.role_family == role_family)
    if seniority:
        q = q.filter(SalaryRecord.seniority == seniority)
    if country:
        q = q.filter(SalaryRecord.country == country)
    rows = q.order_by(SalaryRecord.country, SalaryRecord.role_family).all()
    return [SalaryOut.model_validate(r) for r in rows]


@router.post("/query", response_model=list[SalaryOut])
def query_salary(payload: SalaryQuery, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list_salary(payload.role_family, payload.seniority, payload.country, db, _)
