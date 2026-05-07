from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import TimestampedOut


class ApplicationOut(TimestampedOut):
    user_id: int
    job_id: int
    stage: str
    notes: str
    timeline: list[dict]
    next_action: str | None
    next_action_at: datetime | None


class ApplicationIn(BaseModel):
    job_id: int
    stage: str = "lead"
    notes: str = ""
    next_action: str | None = None
    next_action_at: datetime | None = None


class ApplicationUpdate(BaseModel):
    stage: str | None = None
    notes: str | None = None
    next_action: str | None = None
    next_action_at: datetime | None = None
