"""Google Gemini cloud provider using the official google-genai Python SDK."""

import asyncio
from typing import AsyncGenerator
from google import genai
from google.genai import types

from app.providers.base_provider import BaseLLMProvider, ProviderError
from app.providers.provider_config import provider_settings


def _sanitize_error_message(raw: str, api_key: str) -> str:
    msg = str(raw or "Gemini request failed.")
    if api_key:
        msg = msg.replace(api_key, "[REDACTED_KEY]")
    return msg[:240]


def _classify_gemini_exception(exc: Exception, api_key: str, model: str) -> ProviderError:
    if isinstance(exc, asyncio.TimeoutError):
        return ProviderError(
            code="timeout",
            message=f"Gemini ({model}) timed out after {int(provider_settings.gemini_timeout_seconds)}s.",
            fallback_available=True,
        )
    low = _sanitize_error_message(str(exc), api_key).lower()
    if "api_key" in low or "api key" in low or "401" in low or "403" in low or "permission" in low:
        return ProviderError(
            code="invalid_api_key",
            message="Gemini API key was rejected or lacks permission for this model.",
            fallback_available=True,
        )
    if "429" in low or "quota" in low or "rate" in low or "resource_exhausted" in low:
        return ProviderError(
            code="rate_limited",
            message="Gemini rate limit or quota reached. Please wait or switch to SIM Local.",
            fallback_available=True,
        )
    if "404" in low or "not found" in low or "unsupported" in low:
        return ProviderError(
            code="model_unavailable",
            message=f"Configured Gemini model '{model}' is unavailable for this API project.",
            fallback_available=True,
        )
    if "connect" in low or "network" in low or "dns" in low or "timeout" in low:
        return ProviderError(
            code="network_unavailable",
            message="Unable to reach Google Gemini API over the network.",
            fallback_available=True,
        )
    return ProviderError(
        code="provider_error",
        message=f"Gemini service error: {_sanitize_error_message(str(exc), api_key)}",
        fallback_available=True,
    )


def _convert_messages(messages: list[dict[str, str]]) -> tuple[str | None, list[types.Content]]:
    system_parts: list[str] = []
    contents: list[types.Content] = []
    for msg in messages:
        role = msg.get("role", "user")
        text = (msg.get("content") or "").strip()
        if not text:
            continue
        if role == "system":
            system_parts.append(text)
        elif role == "assistant":
            contents.append(types.Content(role="model", parts=[types.Part.from_text(text=text)]))
        else:
            contents.append(types.Content(role="user", parts=[types.Part.from_text(text=text)]))
    system_instruction = "\n".join(system_parts) if system_parts else None
    return system_instruction, contents


class GeminiProvider(BaseLLMProvider):
    provider_id = "cloud"
    is_cloud = True

    def _get_client_and_key(self) -> tuple[genai.Client, str]:
        api_key = provider_settings.gemini_api_key.get_secret_value().strip()
        if not api_key:
            raise ProviderError(
                code="missing_api_key",
                message="GEMINI_API_KEY is not configured in backend/.env.",
                fallback_available=True,
            )
        return genai.Client(api_key=api_key), api_key

    async def stream_chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.3,
    ) -> AsyncGenerator[str, None]:
        target_model = model or provider_settings.gemini_model
        client, api_key = self._get_client_and_key()
        system_instruction, contents = _convert_messages(messages)
        config = types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=1024,
            system_instruction=system_instruction,
        )
        timeout_s = float(provider_settings.gemini_timeout_seconds)
        try:
            stream = await asyncio.wait_for(
                client.aio.models.generate_content_stream(
                    model=target_model,
                    contents=contents,
                    config=config,
                ),
                timeout=timeout_s,
            )
            async for chunk in stream:
                text = getattr(chunk, "text", None)
                if text:
                    yield text
        except asyncio.CancelledError:
            raise
        except ProviderError:
            raise
        except Exception as exc:
            raise _classify_gemini_exception(exc, api_key, target_model) from exc

    async def complete_chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.3,
    ) -> str:
        parts: list[str] = []
        async for tok in self.stream_chat(messages=messages, model=model, temperature=temperature):
            parts.append(tok)
        return "".join(parts)

    async def check_status(self) -> dict:
        target_model = provider_settings.gemini_model
        if not provider_settings.sim_cloud_enabled:
            return {
                "provider": "cloud",
                "connected": False,
                "model": target_model,
                "configured": provider_settings.is_gemini_configured,
                "error": "SIM Cloud is disabled (SIM_CLOUD_ENABLED=false).",
            }
        try:
            client, api_key = self._get_client_and_key()
        except ProviderError as exc:
            return {
                "provider": "cloud",
                "connected": False,
                "model": target_model,
                "configured": False,
                "error": exc.message,
            }
        try:
            info = await asyncio.wait_for(
                client.aio.models.get(model=target_model),
                timeout=min(10.0, float(provider_settings.gemini_timeout_seconds)),
            )
            return {
                "provider": "cloud",
                "connected": True,
                "model": getattr(info, "name", target_model) or target_model,
                "configured": True,
                "error": None,
            }
        except Exception as exc:
            err = _classify_gemini_exception(exc, api_key, target_model)
            return {
                "provider": "cloud",
                "connected": False,
                "model": target_model,
                "configured": True,
                "error": err.message,
            }
