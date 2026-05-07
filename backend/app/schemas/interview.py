from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import TimestampedOut


class StarOut(TimestampedOut):
    theme: str
    title: str
    situation: str
    task: str
    action: str
    result: str
    keywords: list[str]


class StarRequest(BaseModel):
    theme: str  # crisis | oem_conflict | claim | schedule_recovery | exec_comm
    job_id: int | None = None
    language: str = "en"
