from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TimestampedOut(ORMModel):
    id: int
    created_at: datetime
    updated_at: datetime


class Page(BaseModel):
    items: list
    total: int
    limit: int
    offset: int
