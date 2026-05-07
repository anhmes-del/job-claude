"""STAR generator for interview prep, themed for the wind-EPC professional."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.job import Job
from app.models.star import StarStory
from app.models.user import User
from app.services.ai.llm import llm

THEMES = {
    "crisis": {
        "title": "Foundation acceptance under OEM challenge",
        "situation": (
            "On a utility-scale onshore wind project the OEM (Goldwind) challenged the concrete "
            "quality of multiple turbine foundations after rain infiltration during pouring."
        ),
        "task": (
            "As Site Manager I had to either accept a ~2 billion VND OEM-proposed repair scope or "
            "defend the foundation with an evidence-first acceptance case while protecting COD."
        ),
        "action": (
            "I commissioned independent ultrasonic pulse velocity testing and Schmidt-hammer rebound "
            "checks on every disputed foundation, audited the pour records and rain-infiltration "
            "windows, walked the OEM through the test data on site, and chaired a joint engineering "
            "review with the consultant. I documented all results in a single acceptance dossier and "
            "escalated to the executive sponsor only after the technical case was closed."
        ),
        "result": (
            "All disputed foundations were accepted on evidence — UT and Schmidt-hammer values within "
            "spec — the OEM repair scope (~2 billion VND) was avoided, and we preserved the COD plan."
        ),
        "keywords": ["foundation", "OEM", "Goldwind", "UT", "Schmidt hammer", "QAQC", "claim", "evidence", "COD"],
    },
    "oem_conflict": {
        "title": "Anchor-bolt elongation investigation with QIS modulus ~160 GPa",
        "situation": (
            "An anchor-bolt batch on the project showed an elastic modulus of around 160 GPa from the "
            "QIS test, with 24 out of 200 bolts exceeding the allowable elongation."
        ),
        "task": (
            "I had to coordinate the OEM, the EPC contractor and the independent consultant to confirm "
            "scope, isolate the affected bolts and protect tower-erection schedule."
        ),
        "action": (
            "I called a joint technical workshop, mapped each bolt by foundation, ran pre-load and "
            "elongation re-checks under controlled conditions, and defended a bolt-first remediation "
            "strategy (replace only the 24 outliers) over a blanket-replacement option pushed by the OEM."
        ),
        "result": (
            "Targeted replacement of the 24 outlier bolts was approved. Tower erection resumed within "
            "the recovery window and the project avoided an unjustified blanket-replacement scope."
        ),
        "keywords": ["anchor bolt", "elastic modulus", "elongation", "OEM", "QIS", "tower"],
    },
    "claim": {
        "title": "Contractor advance claim — preventing site abandonment",
        "situation": (
            "The civil contractor submitted a request for an extra advance of around 1 billion VND, "
            "with a credible risk of site abandonment if rejected outright."
        ),
        "task": (
            "I had to analyse commercial exposure, decide a counter-offer envelope, and keep the work "
            "front advancing to protect the COD."
        ),
        "action": (
            "I built a cash-flow exposure model against contracted milestones, separated legitimate "
            "cost pressure from speculative claim, drafted a structured counter-offer with milestone "
            "linked release, and chaired the contractor escalation with my commercial and legal "
            "counterparts present."
        ),
        "result": (
            "The contractor accepted the milestone-linked structure, abandonment risk was removed and "
            "exposure was contained inside the project contingency."
        ),
        "keywords": ["claim", "contractor", "exposure", "milestone", "COD", "negotiation"],
    },
    "schedule_recovery": {
        "title": "COD recovery on a delayed wind project",
        "situation": (
            "Cumulative slippage on civil works and tower erection threatened the contractual COD by "
            "several weeks."
        ),
        "task": (
            "I had to compress the critical path, hold contractors accountable and communicate "
            "credible recovery to the board."
        ),
        "action": (
            "I rebuilt the critical path around tower-erection float, added shift work on foundation "
            "curing, ran daily look-ahead meetings with each lead and owned a single weekly board "
            "report with risk colours and committed dates."
        ),
        "result": (
            "Recovered the slippage and met the contractual COD inside the agreed risk envelope."
        ),
        "keywords": ["COD", "schedule", "recovery", "critical path", "board reporting"],
    },
    "exec_comm": {
        "title": "Briefing the board on a multi-front site issue",
        "situation": (
            "Within one month the project surfaced a foundation OEM challenge, an anchor-bolt "
            "elongation case and a contractor advance claim — all live, all material to COD."
        ),
        "task": (
            "I needed to give the board a single, credible picture and clear decisions to make."
        ),
        "action": (
            "I produced one-page briefs per topic — facts, options, recommendation, residual risk — "
            "delivered them in a 30-minute board session, and locked decisions on the spot."
        ),
        "result": (
            "The board approved the evidence-first foundation acceptance, the targeted bolt "
            "remediation and the milestone-linked claim structure in a single sitting."
        ),
        "keywords": ["board", "executive", "communication", "decisions", "risk"],
    },
}


def generate_star(db: Session, *, user: User, theme: str, job: Job | None, language: str) -> StarStory:
    base = THEMES.get(theme) or THEMES["crisis"]
    s = StarStory(
        user_id=user.id,
        evidence_id=None,
        theme=theme,
        title=base["title"],
        situation=base["situation"],
        task=base["task"],
        action=base["action"],
        result=base["result"],
        keywords=list(base["keywords"]),
    )

    # Optional LLM rewrite tuned for a specific job, only if available.
    if job is not None:
        prompt = (
            f"Rewrite this STAR story to align with the role '{job.title}' at "
            f"'{job.company_name}'. Keep the same facts and metrics; tighten language; "
            "return JSON with keys situation, task, action, result.\n\n"
            f"SITUATION:\n{s.situation}\n\nTASK:\n{s.task}\n\nACTION:\n{s.action}\n\nRESULT:\n{s.result}"
        )
        out = llm().generate(prompt, system="You are an interview coach for senior EPC managers.", temperature=0.2)
        if out and "{" in out:
            try:
                import json

                data = json.loads(out[out.index("{") : out.rindex("}") + 1])
                for k in ("situation", "task", "action", "result"):
                    if isinstance(data.get(k), str) and data[k].strip():
                        setattr(s, k, data[k].strip())
            except Exception:
                pass
    return s
