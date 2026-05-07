from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.models.evidence import Achievement, Evidence, EvidenceChunk
from app.services.ai.embeddings import embed_text

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120

# Domain-specific signal patterns for the wind-EPC professional.
PATTERNS: list[tuple[str, str, float]] = [
    # category, regex, base weight
    ("dispute", r"(OEM|Goldwind|GE|Vestas|Siemens).{0,80}(dispute|claim|reject|challenge)", 1.6),
    ("dispute", r"(rain|water).{0,40}(infiltrat|ingress).{0,40}(concrete|pour)", 1.5),
    ("dispute", r"(Schmidt|ultrason|UT).{0,30}(test|hammer)", 1.4),
    ("risk", r"(anchor bolt|elastic modulus|elongation|preload|tension)", 1.7),
    ("risk", r"(tilt|inclin|verticalit).{0,30}(tower|pole)", 1.4),
    ("risk", r"cable.{0,20}(damage|fault|short)", 1.2),
    ("cost_saving", r"(saved|reduced|avoid).{0,30}(\d[\d.,]*)\s*(VND|USD|billion|million|m|bn)", 1.8),
    ("cost_saving", r"\b(repair|rework).{0,30}avoid", 1.4),
    ("delay", r"(delay|behind|recover|catch up).{0,40}(schedule|COD|deadline)", 1.5),
    ("delay", r"COD|commercial operation date", 1.3),
    ("leadership", r"(coordinat|chair|led|manag|supervis).{0,30}(OEM|contractor|consultant|government|community)", 1.5),
    ("leadership", r"(executiv|board).{0,20}(report|brief|present)", 1.4),
    ("leadership", r"(stakeholder|negotiat|escalat)", 1.2),
    ("achievement", r"(\d[\d.,]*)\s*(MW|turbine|tower|foundation)", 1.3),
    ("achievement", r"(\d[\d.,]*)\s*%\s*(complet|progress|reduct)", 1.2),
    ("achievement", r"(QAQC|HSE|quality|safety).{0,30}(zero|no|incident|nonconformance)", 1.3),
]

SKILL_LEXICON = {
    "EPC", "QAQC", "HSE", "Foundation", "Tower erection", "Anchor bolt", "Cable",
    "Commissioning", "OEM coordination", "Contractor management", "Stakeholder management",
    "Claim management", "Schedule recovery", "Cost control", "Board reporting",
    "Site management", "Wind", "Solar", "Owner Engineer", "MV/HV", "Grid connection",
    "Civil works", "Concrete", "Goldwind", "GE", "Vestas", "Siemens Gamesa",
}


def _chunk(text_in: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    text_in = re.sub(r"[ \t]+", " ", text_in or "").strip()
    if not text_in:
        return []
    out: list[str] = []
    i = 0
    n = len(text_in)
    while i < n:
        end = min(i + size, n)
        # try to break on a paragraph or sentence
        if end < n:
            slice_ = text_in[i:end]
            for sep in ("\n\n", "\n", ". ", "; "):
                idx = slice_.rfind(sep)
                if idx > size * 0.5:
                    end = i + idx + len(sep)
                    break
        out.append(text_in[i:end].strip())
        if end >= n:
            break
        i = max(end - overlap, i + 1)
    return [c for c in out if c]


def _summarize(text_in: str, max_chars: int = 480) -> str:
    s = re.sub(r"\s+", " ", text_in or "").strip()
    if len(s) <= max_chars:
        return s
    return s[: max_chars - 1].rsplit(" ", 1)[0] + "…"


def _detect_skills(text_in: str) -> list[str]:
    found: list[str] = []
    low = text_in.lower()
    for sk in SKILL_LEXICON:
        if sk.lower() in low:
            found.append(sk)
    return sorted(set(found))


def _extract_achievements(text_in: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    sentences = re.split(r"(?<=[.!?])\s+", text_in)
    for s in sentences:
        s_clean = s.strip()
        if len(s_clean) < 20:
            continue
        for cat, rx, w in PATTERNS:
            if re.search(rx, s_clean, flags=re.IGNORECASE):
                qty = None
                m = re.search(r"(\d[\d.,]*)\s*(VND|USD|MW|billion|million|%|bn)", s_clean, re.IGNORECASE)
                if m:
                    qty = m.group(0)
                title = s_clean if len(s_clean) <= 140 else s_clean[:137] + "..."
                out.append(
                    {
                        "category": cat,
                        "title": title,
                        "description": s_clean,
                        "quantification": qty,
                        "impact": qty,
                        "skills": _detect_skills(s_clean),
                        "weight": w,
                    }
                )
                break
    # de-dup by title
    seen: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for a in out:
        if a["title"] in seen:
            continue
        seen.add(a["title"])
        deduped.append(a)
    return deduped[:25]


def ingest_text(
    db: Session,
    *,
    title: str,
    text: str,
    source: str,
    project: str | None,
    role: str | None,
    tags: list[str],
    meta: dict[str, Any],
    file_path: str | None = None,
    mime_type: str | None = None,
) -> Evidence:
    text = text or ""
    e = Evidence(
        title=title,
        source=source,
        project=project,
        role=role,
        file_path=file_path,
        mime_type=mime_type,
        raw_text=text,
        summary=_summarize(text),
        tags=tags or _detect_skills(text)[:8],
        meta=meta,
    )
    db.add(e)
    db.flush()  # get id
    for i, chunk in enumerate(_chunk(text)):
        try:
            emb = embed_text(chunk)
        except Exception as exc:
            logger.warning("embed failed at chunk {}: {}", i, exc)
            emb = None
        db.add(EvidenceChunk(evidence_id=e.id, seq=i, content=chunk, embedding=emb))
    for a in _extract_achievements(text):
        db.add(Achievement(evidence_id=e.id, **a))
    db.commit()
    db.refresh(e)
    return e


def semantic_search(db: Session, query: str, limit: int = 8) -> list[dict[str, Any]]:
    if not query.strip():
        return []
    q_emb = embed_text(query)
    # pgvector cosine distance
    sql = text(
        """
        SELECT ec.id, ec.evidence_id, ec.seq, ec.content,
               1 - (ec.embedding <=> CAST(:emb AS vector)) AS similarity,
               e.title, e.project, e.role
        FROM evidence_chunks ec
        JOIN evidence e ON e.id = ec.evidence_id
        WHERE ec.embedding IS NOT NULL
        ORDER BY ec.embedding <=> CAST(:emb AS vector)
        LIMIT :lim
        """
    )
    try:
        rows = db.execute(sql, {"emb": q_emb, "lim": limit}).all()
    except Exception as e:
        # When the DB is missing pgvector or chunks have no embeddings, fall back to LIKE.
        logger.debug("vector search failed, falling back: {}", e)
        rows = db.execute(
            select(EvidenceChunk).where(EvidenceChunk.content.ilike(f"%{query}%")).limit(limit)
        ).all()
        return [
            {
                "chunk_id": c.id,
                "evidence_id": c.evidence_id,
                "seq": c.seq,
                "content": c.content,
                "similarity": 0.0,
                "title": "",
            }
            for (c,) in rows
        ]
    return [
        {
            "chunk_id": r.id,
            "evidence_id": r.evidence_id,
            "seq": r.seq,
            "content": r.content,
            "similarity": float(r.similarity),
            "title": r.title,
            "project": r.project,
            "role": r.role,
        }
        for r in rows
    ]
