from __future__ import annotations

from sqlalchemy import Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin


class SalaryRecord(IdMixin, TimestampMixin, Base):
    __tablename__ = "salary_records"

    role_family: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    seniority: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    country: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    currency: Mapped[str] = mapped_column(String(8), nullable=False)
    period: Mapped[str] = mapped_column(String(16), nullable=False, default="month")  # month | year
    p25: Mapped[float] = mapped_column(Float, nullable=False)
    p50: Mapped[float] = mapped_column(Float, nullable=False)
    p75: Mapped[float] = mapped_column(Float, nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False, default="internal")
    sample_size: Mapped[int] = mapped_column(default=0)
