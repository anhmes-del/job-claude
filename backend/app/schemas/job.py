from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedOut


class JobIn(BaseModel):
    source: str = "manual"
    external_id: str
    title: str
    company_name: str = ""
    country: str | None = None
    location: str | None = None
    role_family: str | None = None
    seniority: str | None = None
    contract_type: str | None = None
    remote: bool = False
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_period: str | None = None
    description: str = ""
    requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    url: str | None = None
    posted_at: datetime | None = None


class JobOut(TimestampedOut):
    source: str
    external_id: str
    title: str
    company_id: int | None = None
    company_name: str
    country: str | None = None
    location: str | None = None
    role_family: str | None = None
    seniority: str | None = None
    contract_type: str | None = None
    remote: bool
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_period: str | None = None
    description: str
    requirements: list[str]
    responsibilities: list[str]
    keywords: list[str]
    url: str | None = None
    posted_at: datetime | None = None


class JobSearchIn(BaseModel):
    role: str | None = None
    country: str | None = None
    company: str | None = None
    remote: bool | None = None
    contract_type: str | None = None
    salary_min: float | None = None
    keyword: str | None = None
    limit: int = 50
    offset: int = 0


class ScrapeIn(BaseModel):
    sources: list[str] = Field(
        default_factory=lambda: ["linkedin", "vietnamworks", "topcv", "careerbuilder"]
    )
    role: str = "site manager"
    countries: list[str] = Field(default_factory=lambda: ["VN", "TH", "PH", "TW", "AU"])
    max_per_source: int = 25
