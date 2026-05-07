from __future__ import annotations

from typing import Any

from sqlalchemy import JSON, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin


class Company(IdMixin, TimestampMixin, Base):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    kind: Mapped[str] = mapped_column(String(64), nullable=False, default="developer")  # developer | epc | oem | consultant
    country: Mapped[str | None] = mapped_column(String(64), nullable=True)
    website: Mapped[str | None] = mapped_column(String(512), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    hiring_signal: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    financial_signal: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    expansion_signal: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    risk_signal: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    pipeline_mw: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    notes: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
