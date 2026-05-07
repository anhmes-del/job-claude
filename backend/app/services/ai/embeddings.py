from __future__ import annotations

import hashlib
import math
from functools import lru_cache

from app.core.config import settings
from app.core.logging import logger


@lru_cache(maxsize=1)
def _local_model():
    try:
        from sentence_transformers import SentenceTransformer

        m = SentenceTransformer(settings.embed_model)
        logger.info("loaded local embedder: {}", settings.embed_model)
        return m
    except Exception as e:  # pragma: no cover - import path
        logger.warning("sentence-transformers unavailable: {}", e)
        return None


def _hash_embed(text: str, dim: int) -> list[float]:
    """Deterministic fallback when no model is available — based on hashed bag-of-words.

    Not state-of-the-art but enables local development without GPUs / extra downloads.
    """
    vec = [0.0] * dim
    if not text:
        return vec
    for tok in text.lower().split():
        h = int.from_bytes(hashlib.sha256(tok.encode()).digest()[:8], "little")
        vec[h % dim] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def embed_text(text: str) -> list[float]:
    text = (text or "").strip()
    if settings.embed_backend == "ollama":
        from app.services.ai.ollama_client import OllamaError, default_ollama

        try:
            v = default_ollama().embed(text)
            if v:
                return v
        except OllamaError:
            pass
    if settings.embed_backend == "local":
        m = _local_model()
        if m is not None:
            v = m.encode(text, normalize_embeddings=True).tolist()
            return v
    return _hash_embed(text, settings.embed_dim)


def cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(x * x for x in b)) or 1.0
    return dot / (na * nb)
