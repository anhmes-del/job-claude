from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from app.schemas.common import TimestampedOut


class FitScoreOut(TimestampedOut):
    job_id: int
    user_id: int
    score: float
    breakdown: dict[str, Any]
    explanation: str


class FitRequest(BaseModel):
    job_id: int
