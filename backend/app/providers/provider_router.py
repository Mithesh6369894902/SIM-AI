"""Server-side provider authorization and routing between SIM Local (Ollama) and SIM Cloud (Gemini)."""

from fastapi import HTTPException

from app.config import settings
from app.providers.base_provider import BaseLLMProvider
from app.providers.gemini_provider import GeminiProvider
from app.providers.ollama_provider import OllamaProvider
from app.providers.provider_config import provider_settings


def authorize_and_select_provider(
    requested_provider: str | None,
    *,
    context_mode: str = "intelligence",
    cloud_consent: bool = False,
    ollama_base_url: str | None = None,
    ollama_model: str | None = None,
) -> BaseLLMProvider:
    """
    Enforce strict server-side provider boundaries:
    - Shield Mode is unconditionally local-only (fail closed).
    - Cloud Mode requires SIM_CLOUD_ENABLED=true, configured GEMINI_API_KEY, and explicit user consent.
    """
    req = (requested_provider or "local").strip().lower()

    if context_mode == "shield":
        if req != "local" or provider_settings.shield_cloud_enabled:
            raise HTTPException(
                status_code=403,
                detail="SIM Shield is strictly local-only. Cloud providers are never permitted for Shield.",
            )
        return OllamaProvider(base_url=ollama_base_url, default_model=ollama_model)

    if req == "cloud":
        if not provider_settings.sim_cloud_enabled:
            raise HTTPException(
                status_code=403,
                detail="SIM Cloud is disabled on this server (SIM_CLOUD_ENABLED=false).",
            )
        if not provider_settings.is_gemini_configured:
            raise HTTPException(
                status_code=400,
                detail="GEMINI_API_KEY is not configured. Add it to backend/.env or use SIM Local.",
            )
        if not cloud_consent:
            raise HTTPException(
                status_code=403,
                detail="Explicit cloud processing consent is required before sending messages to Google Gemini.",
            )
        return GeminiProvider()

    if not settings.effective_ollama_enabled:
        raise HTTPException(
            status_code=400,
            detail="Local AI is available in the desktop/local setup.",
        )

    return OllamaProvider(base_url=ollama_base_url, default_model=ollama_model)
