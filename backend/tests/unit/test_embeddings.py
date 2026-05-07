from __future__ import annotations

from app.services.ai.embeddings import _hash_embed, cosine
from app.core.config import settings


def test_hash_embed_dim_matches_settings():
    v = _hash_embed("foundation OEM Goldwind", settings.embed_dim)
    assert len(v) == settings.embed_dim


def test_cosine_self_is_one_for_nonzero_vector():
    v = _hash_embed("anchor bolt elongation", settings.embed_dim)
    assert cosine(v, v) > 0.999


def test_cosine_zero_vector_is_zero():
    z = [0.0] * settings.embed_dim
    v = _hash_embed("schedule recovery", settings.embed_dim)
    assert cosine(z, v) == 0.0


def test_cosine_dimension_mismatch_returns_zero():
    a = [1.0, 0.0]
    b = [0.0, 1.0, 0.0]
    assert cosine(a, b) == 0.0
