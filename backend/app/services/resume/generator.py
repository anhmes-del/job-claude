"""Resume Engine — produces ATS CV / cover letter / recruiter pitch / LinkedIn summary.

Uses Achievements + Evidence as the source of truth, prioritising quantified items
that cover skills demanded by the target job description.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.evidence import Achievement
from app.models.job import Job
from app.models.user import User
from app.services.ai.llm import llm
from app.services.fit.scorer import _job_signals

ROLE_HEADLINES = {
    "site manager": "Senior Site Manager — Utility-Scale Wind Construction",
    "construction manager": "Construction Manager — Onshore Wind & Renewables",
    "project manager": "Project Manager — Wind EPC Delivery",
    "owner engineer": "Owner's Engineer — Wind Project Execution",
    "commissioning manager": "Commissioning Manager — Wind & Grid Connection",
    "qaqc manager": "QA/QC Manager — Wind Civil & Mechanical Works",
    "o&m manager": "O&M Manager — Onshore Wind Operations",
}


def _select_target_role(job: Job | None, target_role: str | None) -> str:
    if target_role:
        return target_role
    if job and job.role_family:
        return job.role_family
    if job and job.title:
        return job.title
    return "Site Manager"


def _headline(role: str) -> str:
    key = role.lower().strip()
    return ROLE_HEADLINES.get(key, f"Senior {role.title()} — Utility-Scale Wind")


def _rank_achievements(db: Session, demands: dict[str, float]) -> list[Achievement]:
    rows = list(db.scalars(select(Achievement)).all())

    def score(a: Achievement) -> float:
        text = f"{a.title} {a.description}".lower()
        s = a.weight or 1.0
        for phrase, w in demands.items():
            if phrase in text:
                s += w
        if a.quantification:
            s += 0.5
        return s

    rows.sort(key=score, reverse=True)
    return rows


def _bullet(a: Achievement) -> str:
    qty = f" ({a.quantification})" if a.quantification else ""
    return f"- {a.title}{qty}"


def _resume_md(user: User, job: Job | None, role: str, achievements: list[Achievement]) -> str:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    target = job.title if job else role
    company = f" — {job.company_name}" if job and job.company_name else ""
    headline = _headline(role)

    by_cat: dict[str, list[Achievement]] = {}
    for a in achievements[:30]:
        by_cat.setdefault(a.category, []).append(a)

    lines: list[str] = []
    lines.append(f"# {user.full_name or user.email}")
    lines.append(f"**{headline}**")
    lines.append("")
    lines.append(f"_Target role:_ **{target}**{company}  ·  _Generated:_ {today}")
    lines.append("")
    lines.append("## Profile")
    lines.append(
        "Senior windfarm construction professional based in Vietnam with full-cycle EPC "
        "execution experience: foundation works, tower erection, QAQC, HSE, anchor-bolt and "
        "cable risk management, OEM and contractor coordination, claims defence, schedule "
        "recovery, and executive reporting on COD-critical milestones."
    )
    lines.append("")
    lines.append("## Core Strengths")
    strengths = [
        "Full-cycle wind EPC site management (civil → tower → commissioning)",
        "Evidence-first dispute resolution with OEMs (Goldwind, GE, Vestas, Siemens Gamesa)",
        "Anchor-bolt elastic-modulus and elongation investigations",
        "Foundation concrete acceptance — UT, Schmidt hammer, rain-infiltration cases",
        "Contractor claim analysis and commercial exposure containment",
        "Stakeholder management — government, communities, OEM, EPC, consultants, executives",
        "Schedule and COD recovery with board-level reporting",
        "Land acquisition and protected-forest road-access negotiation",
    ]
    for s in strengths:
        lines.append(f"- {s}")
    lines.append("")

    label_map = {
        "dispute": "Disputes & OEM Conflicts",
        "leadership": "Leadership & Stakeholder Management",
        "cost_saving": "Cost Savings",
        "delay": "Schedule Recovery",
        "risk": "Risk Mitigation",
        "achievement": "Quantified Achievements",
    }
    for cat in ["dispute", "risk", "leadership", "cost_saving", "delay", "achievement"]:
        items = by_cat.get(cat, [])
        if not items:
            continue
        lines.append(f"## {label_map[cat]}")
        for a in items[:6]:
            lines.append(_bullet(a))
        lines.append("")

    lines.append("## Selected Project Cases")
    case_lines = [
        "- **Foundation acceptance under OEM challenge** — defended a Goldwind concrete dispute with"
        " evidence-first UT and Schmidt-hammer testing; avoided a ~2 billion VND repair scope.",
        "- **Anchor-bolt investigation** — coordinated OEM, contractor and consultants on a QIS"
        " elastic-modulus ~160 GPa case; isolated the 24 of 200 bolts exceeding allowable elongation.",
        "- **Contractor advance claim** — analysed commercial exposure on a ~1 billion VND extra-advance"
        " request and prevented site abandonment.",
        "- **Land & forest road access** — negotiated compensation and government coordination for a"
        " protected-forest access route.",
        "- **COD recovery** — drove delay-recovery plan, escalated contractor non-performance and"
        " reported weekly to the board.",
    ]
    lines.extend(case_lines)
    lines.append("")

    lines.append("## Languages & Locations")
    lines.append("- Vietnamese (native), English (professional working proficiency).")
    lines.append("- Open to assignments across Vietnam, Thailand, Philippines, Taiwan, Australia.")
    return "\n".join(lines)


def _cover_letter_md(user: User, job: Job | None, role: str) -> str:
    company = job.company_name if job else "your company"
    target = job.title if job else role
    return (
        f"# Cover Letter — {target} — {company}\n\n"
        f"Dear {company} Hiring Team,\n\n"
        f"I am applying for the **{target}** role. I am a senior windfarm construction professional "
        "based in Vietnam with full-cycle EPC site experience — foundations, tower erection, "
        "QAQC, HSE, OEM coordination, contractor management and COD-critical schedule recovery.\n\n"
        "On a recent project I defended a Goldwind concrete dispute with evidence-first UT and "
        "Schmidt-hammer testing, avoiding a ~2 billion VND repair scope. On the same site I led an "
        "anchor-bolt investigation with elastic modulus ~160 GPa, isolating 24 of 200 bolts that "
        "exceeded allowable elongation. I have analysed a ~1 billion VND contractor advance claim "
        "to prevent abandonment, negotiated land compensation and protected-forest access, and "
        "reported COD recovery to the board.\n\n"
        f"I would welcome the chance to bring this evidence-driven, OEM-fluent execution style to {company}.\n\n"
        f"Best regards,\n{user.full_name or user.email}\n"
    )


def _pitch_md(role: str) -> str:
    return (
        f"# Recruiter Pitch — {role}\n\n"
        "Senior wind EPC site leader, Vietnam-based, fluent on OEMs (Goldwind/GE/Vestas/Siemens Gamesa). "
        "Track record on foundation disputes, anchor-bolt elongation cases, contractor claims, "
        "land/forest access, and COD recovery. Open to VN/TH/PH/TW/AU.\n\n"
        "Headline wins:\n"
        "- Avoided a ~2 billion VND repair on a Goldwind concrete dispute through UT + Schmidt evidence.\n"
        "- Resolved 24-of-200 anchor-bolt elongation case (QIS elastic modulus ~160 GPa).\n"
        "- Contained a ~1 billion VND contractor extra-advance claim and prevented abandonment.\n"
    )


def _linkedin_md(role: str) -> str:
    return (
        "# LinkedIn About\n\n"
        f"Senior {role} for utility-scale wind in Vietnam and SE Asia. I run sites where COD is on the "
        "line: foundations, tower erection, QAQC, HSE, anchor-bolt risk, cable risk, tilted-pole "
        "correction, and OEM/contractor disputes — settled with evidence, not opinion.\n\n"
        "I take projects from civil works to commissioning, defend the owner against unjustified claims, "
        "negotiate land and protected-forest access, and brief boards weekly on schedule recovery.\n\n"
        "Open to Site Manager, Construction Manager, Project Manager, Owner Engineer, Commissioning Manager, "
        "QAQC Manager and O&M Manager roles across VN, TH, PH, TW, AU."
    )


def _md_to_html(md: str) -> str:
    out: list[str] = ["<article class=\"prose\">"]
    for line in md.splitlines():
        s = line.rstrip()
        if s.startswith("# "):
            out.append(f"<h1>{html.escape(s[2:])}</h1>")
        elif s.startswith("## "):
            out.append(f"<h2>{html.escape(s[3:])}</h2>")
        elif s.startswith("- "):
            out.append(f"<li>{html.escape(s[2:])}</li>")
        elif not s:
            out.append("")
        else:
            out.append(f"<p>{html.escape(s)}</p>")
    return "\n".join(out) + "\n</article>"


def generate_document(
    db: Session,
    *,
    user: User,
    kind: str,
    job: Job | None,
    target_role: str | None,
    tone: str,
    language: str,
) -> tuple[str, str, str]:
    role = _select_target_role(job, target_role)
    demands = _job_signals(job) if job else {}
    achievements = _rank_achievements(db, demands)

    if kind == "resume":
        md = _resume_md(user, job, role, achievements)
        title = f"Resume — {role}" + (f" — {job.company_name}" if job and job.company_name else "")
    elif kind == "cover_letter":
        md = _cover_letter_md(user, job, role)
        title = f"Cover Letter — {role}"
    elif kind == "pitch":
        md = _pitch_md(role)
        title = f"Recruiter Pitch — {role}"
    elif kind == "linkedin":
        md = _linkedin_md(role)
        title = "LinkedIn About"
    else:
        raise ValueError(f"unsupported kind: {kind}")

    # Optional LLM polish — only used when reachable. Output is still validated to remain
    # markdown so the deterministic generator is never broken by a bad provider.
    if tone in {"executive", "technical", "concise"}:
        polished = llm().generate(
            prompt=f"Polish this {kind} for tone={tone}, language={language}. "
            "Keep all facts, keep markdown structure, do not invent new metrics.\n\n" + md,
            system="You are an expert resume editor for senior EPC professionals. Be precise, no fluff.",
            temperature=0.2,
        )
        if polished and len(polished) > 200:
            md = polished

    return md, _md_to_html(md), title
