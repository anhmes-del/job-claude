from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedOut


class EvidenceIn(BaseModel):
    title: str
    project: str | None = None
    role: str | None = None
    raw_text: str = ""
    source: str = "manual"
    tags: list[str] = Field(default_factory=list)
    meta: dict[str, Any] = Field(default_factory=dict)


class EvidenceOut(TimestampedOut):
    title: str
    source: str
    project: str | None = None
    role: str | None = None
    file_path: str | None = None
    mime_type: str | None = None
    summary: str
    tags: list[str]
    meta: dict[str, Any]


class AchievementOut(TimestampedOut):
    evidence_id: int | None = None
    category: str
    title: str
    description: str
    quantification: str | None = None
    impact: str | None = None
    skills: list[str]
    weight: float


class EvidenceDetailOut(EvidenceOut):
    raw_text: str
    achievements: list[AchievementOut] = Field(default_factory=list)


class SearchIn(BaseModel):
    query: str
    limit: int = 8
