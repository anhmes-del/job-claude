from __future__ import annotations

from pydantic import BaseModel


class CountByStage(BaseModel):
    stage: str
    count: int


class DashboardOut(BaseModel):
    pipeline: list[CountByStage]
    avg_fit: float
    top_jobs: list[dict]
    evidence_coverage: dict[str, float]
    salary_trend: list[dict]
    interview_readiness: float
    leadership_portfolio: list[dict]
    application_count: int
    new_jobs_7d: int
