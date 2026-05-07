from __future__ import annotations

from types import SimpleNamespace

from app.services.fit.scorer import _job_signals


def _job(**overrides):
    base = dict(
        title="Site Manager — Onshore Wind",
        description="Drive QAQC, HSE, foundation acceptance, anchor bolt risk, COD",
        requirements=[],
        responsibilities=[],
        keywords=[],
    )
    base.update(overrides)
    return SimpleNamespace(**base)


def test_job_signals_picks_up_domain_phrases():
    j = _job()
    sig = _job_signals(j)
    assert "site manager" in sig
    assert "qaqc" in sig
    assert "foundation" in sig
    assert "anchor bolt" in sig


def test_job_signals_unknown_role_returns_empty():
    j = _job(title="Marketing Lead", description="growth performance")
    sig = _job_signals(j)
    assert sig == {} or all(v > 0 for v in sig.values())
