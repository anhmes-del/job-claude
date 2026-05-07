from __future__ import annotations

import httpx

from app.core.config import settings


class RemoteLLMError(RuntimeError):
    pass


class OpenAICompatibleClient:
    """Works with OpenAI, DeepSeek, and any OpenAI-compatible Chat Completions API."""

    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        if not self.api_key:
            raise RemoteLLMError("api key not configured")
        msgs = []
        if system:
            msgs.append({"role": "system", "content": system})
        msgs.append({"role": "user", "content": prompt})
        body = {"model": self.model, "messages": msgs, "temperature": temperature}
        with httpx.Client(timeout=120.0) as c:
            r = c.post(
                f"{self.base_url}/chat/completions",
                json=body,
                headers={"Authorization": f"Bearer {self.api_key}"},
            )
            r.raise_for_status()
            data = r.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as e:
            raise RemoteLLMError(f"malformed response: {data}") from e


def openai_client() -> OpenAICompatibleClient:
    return OpenAICompatibleClient(settings.openai_api_key, settings.openai_base_url, settings.openai_model)


def deepseek_client() -> OpenAICompatibleClient:
    return OpenAICompatibleClient(settings.deepseek_api_key, settings.deepseek_base_url, settings.deepseek_model)
