from __future__ import annotations

from types import SimpleNamespace

from app.services.resume.generator import _cover_letter_md, _headline, _linkedin_md, _pitch_md, _resume_md


def _user():
    return SimpleNamespace(full_name="Doan Thuy Anh", email="a@b.com")


def _job():
    return SimpleNamespace(
        title="Site Manager",
        company_name="TruongThanh Wind",
        role_family="site manager",
        description="QAQC HSE foundation anchor bolt OEM",
        requirements=[],
        responsibilities=[],
        keywords=[],
    )


def test_resume_contains_target_role_and_signature_cases():
    md = _resume_md(_user(), _job(), "site manager", [])
    assert "Site Manager" in md
    assert "Goldwind" in md
    assert "anchor-bolt" in md.lower() or "anchor bolt" in md.lower()


def test_cover_letter_has_target_company():
    md = _cover_letter_md(_user(), _job(), "site manager")
    assert "TruongThanh Wind" in md


def test_headlines_lookup_falls_back():
    assert "Project Manager" in _headline("project manager")
    fallback = _headline("strange role")
    assert "strange role".title() in fallback


def test_pitch_and_linkedin_are_nonempty():
    assert len(_pitch_md("site manager")) > 100
    assert len(_linkedin_md("site manager")) > 100
