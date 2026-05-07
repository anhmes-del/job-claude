from __future__ import annotations

import os

import pytest

# Force a hash-based embedder and a sqlite-incompatible-but-importable URL fallback.
os.environ.setdefault("EMBED_BACKEND", "hash")
os.environ.setdefault("AI_PROVIDER", "ollama")  # routed through llm() with graceful fallback


@pytest.fixture(autouse=True)
def _isolate_settings(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    yield
