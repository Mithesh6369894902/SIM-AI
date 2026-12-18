"""Provider status and connection testing helpers (never exposes API keys)."""

import time
from app.providers.gemini_provider import GeminiProvider
from app.providers.ollama_provider import OllamaProvider
from app.providers.provider_config import provider_settings


async def get_provider_status(ollama_base_url: str | None = None) -> dict:
    ollama_status = await OllamaProvider(base_url=ollama_base_url).check_status()
    summary = provider_settings.sanitized_summary()
    return {
        **summary,
        "ollama_connected": ollama_status["connected"],
        "ollama_available_models": ollama_status["available_models"],
        "ollama_error": ollama_status["error"],
        "privacy_disclosure": (
            "SIM Local runs 100% on your device via Ollama. "
            "SIM Cloud sends only approved active-chat messages to Google Gemini; "
            "free-tier Gemini content may be used by Google for product improvement. "
            "SIM Shield is permanently restricted to local processing."
        ),
    }


async def test_provider_connection(provider_id: str, ollama_base_url: str | None = None) -> dict:
    t0 = time.perf_counter()
    if provider_id == "cloud":
        status = await GeminiProvider().check_status()
    else:
        status = await OllamaProvider(base_url=ollama_base_url).check_status()
    status["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    return status
