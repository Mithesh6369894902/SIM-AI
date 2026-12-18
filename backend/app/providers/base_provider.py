"""Abstract base class for SIM AI LLM providers."""

from abc import ABC, abstractmethod
from typing import AsyncGenerator


class ProviderError(Exception):
    """Sanitized provider exception that never leaks credentials."""

    def __init__(self, code: str, message: str, fallback_available: bool = True):
        super().__init__(message)
        self.code = code
        self.message = message
        self.fallback_available = fallback_available


class BaseLLMProvider(ABC):
    provider_id: str
    is_cloud: bool

    @abstractmethod
    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.3,
    ) -> AsyncGenerator[str, None]:
        raise NotImplementedError

    @abstractmethod
    async def complete_chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.3,
    ) -> str:
        raise NotImplementedError

    @abstractmethod
    async def check_status(self) -> dict:
        raise NotImplementedError
