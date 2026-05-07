from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import TimestampedOut


class CompanyOut(TimestampedOut):
    name: str
    kind: str
    country: str | None = None
    website: str | None = None
    description: str
    hiring_signal: float
    financial_signal: float
    expansion_signal: float
    risk_signal: float
    pipeline_mw: float


class CompanyIn(BaseModel):
    name: str
    kind: str = "developer"
    country: str | None = None
    website: str | None = None
    description: str = ""
