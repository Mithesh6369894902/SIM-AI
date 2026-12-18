"""Local Ollama provider wrapping SIM AI's existing local LLM client."""

from typing import AsyncGenerator
from app.engines.llm import check_ollama_status, complete_ollama_chat, stream_ollama_chat
from app.providers.base_provider import BaseLLMProvider, ProviderError
from app.providers.provider_config import provider_settings


class OllamaProvider(BaseLLMProvider):
    provider_id = "local"
    is_cloud = False

    def __init__(self, base_url: str | None = None, default_model: str | None = None):
        self.base_url = base_url
        self.default_model = default_model or provider_settings.ollama_model

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.3,
    ) -> AsyncGenerator[str, None]:
        target_model = model or self.default_model
        try:
            async for token in stream_ollama_chat(
                messages=messages,
                model=target_model,
                temperature=temperature,
                base_url=self.base_url,
            ):
                yield token
        except Exception as exc:
            raise ProviderError(
                code="ollama_unavailable",
                message=f"Local Ollama ({target_model}) is unavailable: {exc}",
                fallback_available=False,
            ) from exc

    async def complete_chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.3,
    ) -> str:
        target_model = model or self.default_model
        try:
            return await complete_ollama_chat(
                messages=messages,
                model=target_model,
                temperature=temperature,
                base_url=self.base_url,
            )
        except Exception as exc:
            raise ProviderError(
                code="ollama_unavailable",
                message=f"Local Ollama ({target_model}) is unavailable: {exc}",
                fallback_available=False,
            ) from exc

    async def check_status(self) -> dict:
        ok, models = await check_ollama_status(self.base_url)
        return {
            "provider": "local",
            "connected": ok,
            "model": self.default_model,
            "available_models": models,
            "error": None if ok else "Local Ollama service is offline or unreachable.",
        }
