from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import (
    applications,
    auth,
    company,
    dashboard,
    evidence,
    fit,
    interview,
    jobs,
    resume,
    salary,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(evidence.router)
api_router.include_router(jobs.router)
api_router.include_router(fit.router)
api_router.include_router(resume.router)
api_router.include_router(interview.router)
api_router.include_router(salary.router)
api_router.include_router(company.router)
api_router.include_router(applications.router)
api_router.include_router(dashboard.router)
