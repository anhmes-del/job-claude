from __future__ import annotations

from pydantic import BaseModel

from app.schemas.common import TimestampedOut


class GenerateRequest(BaseModel):
    kind: str  # resume | cover_letter | pitch | linkedin
    job_id: int | None = None
    target_role: str | None = None
    tone: str = "executive"  # executive | technical | concise
    language: str = "en"


class GeneratedDocOut(TimestampedOut):
    user_id: int
    job_id: int | None
    kind: str
    title: str
    content_md: str
    content_html: str
