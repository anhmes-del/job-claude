from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import TimestampedOut


class SalaryOut(TimestampedOut):
    role_family: str
    seniority: str
    country: str
    currency: str
    period: str
    p25: float
    p50: float
    p75: float
    source: str
    sample_size: int


class SalaryQuery(BaseModel):
    role_family: str | None = None
    seniority: str | None = None
    country: str | None = None
