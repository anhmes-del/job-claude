"""Company intelligence — derives signals from local job activity and seed metadata."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.job import Job


def refresh_signals(db: Session, c: Company) -> Company:
    cutoff = datetime.now(timezone.utc) - timedelta(days=60)
    recent = (
        db.query(func.count(Job.id))
        .filter(Job.company_name.ilike(f"%{c.name}%"), Job.created_at >= cutoff)
        .scalar()
        or 0
    )
    senior = (
        db.query(func.count(Job.id))
        .filter(
            Job.company_name.ilike(f"%{c.name}%"),
            Job.seniority.in_(["senior", "lead", "manager", "director"]),
            Job.created_at >= cutoff,
        )
        .scalar()
        or 0
    )
    c.hiring_signal = round(min(recent / 8.0, 1.0), 3)
    c.expansion_signal = round(min(senior / 4.0, 1.0), 3)
    # financial_signal and risk_signal are seeded externally; if missing, hold a neutral 0.5
    if c.financial_signal == 0:
        c.financial_signal = 0.5
    if c.risk_signal == 0:
        c.risk_signal = 0.3
    return c
