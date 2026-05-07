from __future__ import annotations

from app.services.evidence_pipeline import _chunk, _detect_skills, _extract_achievements


def test_chunk_handles_empty_text():
    assert _chunk("") == []


def test_chunk_respects_size():
    text = "Foundation. " * 500
    out = _chunk(text, size=200, overlap=20)
    assert all(len(c) <= 220 for c in out)
    assert len(out) > 1


def test_detect_skills_finds_domain_terms():
    skills = _detect_skills("Site Manager handled QAQC, HSE and Goldwind anchor bolt issues.")
    assert "QAQC" in skills
    assert "HSE" in skills
    assert "Goldwind" in skills
    assert "Anchor bolt" in skills


def test_extract_achievements_finds_dispute_and_cost_saving():
    text = (
        "Goldwind challenged the concrete quality after rain infiltration. "
        "Independent UT and Schmidt hammer testing accepted. "
        "We avoided a 2 billion VND repair scope. "
        "Schedule was recovered against COD."
    )
    out = _extract_achievements(text)
    cats = {a["category"] for a in out}
    assert "dispute" in cats
    assert "cost_saving" in cats
    assert "delay" in cats


def test_extract_achievements_dedup_by_title():
    text = "OEM Goldwind dispute on concrete. OEM Goldwind dispute on concrete."
    out = _extract_achievements(text)
    assert len(out) == 1
