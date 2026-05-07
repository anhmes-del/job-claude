"""Unified LLM dispatcher with graceful fallback to a deterministic local engine.

If no LLM provider is reachable the system still produces high-quality output via
the deterministic generators (resume, STAR, fit) so the app remains useful offline.
"""
from __future__ import annotations

from app.core.config import settings
from app.core.logging import logger
from app.services.ai.ollama_client import OllamaError, default_ollama
from app.services.ai.openai_client import RemoteLLMError, deepseek_client, openai_client


class LLM:
    def __init__(self) -> None:
        self.provider = settings.ai_provider.lower()

    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str | None:
        try:
            if self.provider == "ollama":
                client = default_ollama()
                if not client.healthy():
                    return None
                return client.generate(prompt, system=system, temperature=temperature)
            if self.provider == "openai":
                return openai_client().generate(prompt, system=system, temperature=temperature)
            if self.provider == "deepseek":
                return deepseek_client().generate(prompt, system=system, temperature=temperature)
        except (OllamaError, RemoteLLMError) as e:
            logger.warning("LLM provider {} failed: {}", self.provider, e)
            return None
        except Exception as e:
            # Tenacity RetryError, network errors, model-not-found: fall back to deterministic output.
            logger.warning("LLM provider {} unavailable: {}", self.provider, e)
            return None
        return None


def llm() -> LLM:
    return LLM()
