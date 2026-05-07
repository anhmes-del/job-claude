from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import logger


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_model
        self.embed_model = settings.ollama_embed_model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        body: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if system:
            body["system"] = system
        try:
            with httpx.Client(timeout=120.0) as c:
                r = c.post(f"{self.base_url}/api/generate", json=body)
                r.raise_for_status()
                data = r.json()
        except httpx.HTTPError as e:
            raise OllamaError(str(e)) from e
        return data.get("response", "")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def embed(self, text: str) -> list[float]:
        try:
            with httpx.Client(timeout=60.0) as c:
                r = c.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": self.embed_model, "prompt": text},
                )
                r.raise_for_status()
                return list(r.json().get("embedding", []))
        except httpx.HTTPError as e:
            raise OllamaError(str(e)) from e

    def healthy(self) -> bool:
        try:
            with httpx.Client(timeout=2.0) as c:
                r = c.get(f"{self.base_url}/api/tags")
                return r.status_code == 200
        except httpx.HTTPError as e:
            logger.debug("ollama unhealthy: {}", e)
            return False


def default_ollama() -> OllamaClient:
    return OllamaClient()
