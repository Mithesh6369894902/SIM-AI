"""Phase 9B mocked tests for Hybrid Gemini Cloud + Local Ollama architecture and strict privacy boundaries."""

import asyncio
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.providers import (
    GeminiProvider,
    OllamaProvider,
    ProviderError,
    authorize_and_select_provider,
    provider_settings,
)
from app.engines import shield_session


def test_gemini_provider_missing_and_invalid_api_key_never_leaks_secret():
    fake_secret = "AIzaSyFAKE_CANARY_KEY_991827"
    with patch.object(provider_settings, "gemini_api_key", SecretStr("")):
        with pytest.raises(ProviderError) as exc_info:
            asyncio.run(GeminiProvider().complete_chat([{"role": "user", "content": "hi"}]))
        assert exc_info.value.code == "missing_api_key"
        assert exc_info.value.fallback_available is True

    with patch.object(provider_settings, "gemini_api_key", SecretStr(fake_secret)):
        with patch("app.providers.gemini_provider.genai.Client") as mock_client_cls:
            mock_aio = mock_client_cls.return_value.aio
            mock_aio.models.generate_content_stream.side_effect = RuntimeError(
                f"403 PERMISSION_DENIED for key {fake_secret}"
            )
            with pytest.raises(ProviderError) as exc_info:
                asyncio.run(GeminiProvider().complete_chat([{"role": "user", "content": "hi"}]))
            assert exc_info.value.code == "invalid_api_key"
            assert fake_secret not in exc_info.value.message


def test_gemini_streaming_timeout_rate_limit_and_cancellation():
    async def _fake_stream():
        yield SimpleNamespace(text="Hello ")
        yield SimpleNamespace(text="from Gemini!")

    with patch.object(provider_settings, "gemini_api_key", SecretStr("AIzaSyTEST_MOCK")):
        with patch("app.providers.gemini_provider.genai.Client") as mock_client_cls:
            mock_aio = mock_client_cls.return_value.aio

            async def _coro_stream(*args, **kwargs):
                return _fake_stream()

            mock_aio.models.generate_content_stream.side_effect = _coro_stream
            out = asyncio.run(GeminiProvider().complete_chat([{"role": "user", "content": "hi"}]))
            assert out == "Hello from Gemini!"

            # Timeout
            mock_aio.models.generate_content_stream.side_effect = asyncio.TimeoutError()
            with pytest.raises(ProviderError) as exc_to:
                asyncio.run(GeminiProvider().complete_chat([{"role": "user", "content": "hi"}]))
            assert exc_to.value.code == "timeout"
            assert exc_to.value.fallback_available is True

            # Rate limit
            mock_aio.models.generate_content_stream.side_effect = RuntimeError("429 RESOURCE_EXHAUSTED")
            with pytest.raises(ProviderError) as exc_rl:
                asyncio.run(GeminiProvider().complete_chat([{"role": "user", "content": "hi"}]))
            assert exc_rl.value.code == "rate_limited"

            # Cancellation
            mock_aio.models.generate_content_stream.side_effect = asyncio.CancelledError()
            with pytest.raises(asyncio.CancelledError):
                asyncio.run(GeminiProvider().complete_chat([{"role": "user", "content": "hi"}]))


def test_shield_always_rejects_cloud_provider(test_client: TestClient):
    with pytest.raises(HTTPException) as exc:
        authorize_and_select_provider("cloud", context_mode="shield", cloud_consent=True)
    assert exc.value.status_code == 403

    shield_session.clear_session_tokens()
    tok = test_client.get("/api/shield/token").json()["token"]
    r_an = test_client.post(
        "/api/shield/analyze",
        json={"text": "hello", "provider": "cloud"},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert r_an.status_code == 403

    r_ex = test_client.post(
        "/api/shield/explain",
        json={"assessment_level": "potential_concern", "provider": "cloud"},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert r_ex.status_code == 403


def test_cloud_requires_consent_and_isolates_local_memory(test_client: TestClient):
    # Save a private local bookmark that must NOT be sent to Gemini without explicit approval
    canary_local = "CANARY_LOCAL_SAVED_CONTENT_7731"
    test_client.post(
        "/api/content",
        json={"title": "Private Local Note", "text": canary_local, "platform": "Notes"},
    )

    with patch.object(provider_settings, "sim_cloud_enabled", True), patch.object(
        provider_settings, "gemini_api_key", SecretStr("AIzaSyTEST_MOCK")
    ):
        # Without user consent -> 403
        no_consent = test_client.post(
            "/api/chat",
            json={"message": "Explain async Python", "provider": "cloud", "cloud_consent": False},
        )
        assert no_consent.status_code == 403

        # With user consent -> streams/completes via GeminiProvider, without local saved content
        captured_messages = []

        async def _fake_complete(self, messages, model=None, temperature=0.3):
            captured_messages.extend(messages)
            return "Async Python uses event loops."

        with patch.object(GeminiProvider, "complete_chat", _fake_complete):
            ok_res = test_client.post(
                "/api/chat",
                json={"message": "Explain async Python", "provider": "cloud", "cloud_consent": True},
            )
        assert ok_res.status_code == 200
        joined = json.dumps(captured_messages)
        assert canary_local not in joined


def test_provider_status_endpoint_never_exposes_api_key(test_client: TestClient):
    fake_secret = "AIzaSyNEVER_EXPOSED_123456"
    with patch.object(provider_settings, "gemini_api_key", SecretStr(fake_secret)):
        res = test_client.get("/api/settings/providers")
        assert res.status_code == 200
        body = res.json()
        assert body["gemini_configured"] is True
        assert body["shield_local_only"] is True
        assert fake_secret not in res.text


def test_cloud_stream_error_offers_local_fallback(test_client: TestClient):
    with patch.object(provider_settings, "sim_cloud_enabled", True), patch.object(
        provider_settings, "gemini_api_key", SecretStr("AIzaSyTEST_MOCK")
    ):
        async def _fail_stream(self, messages, model=None, temperature=0.3):
            raise ProviderError("timeout", "Gemini timed out", fallback_available=True)
            yield ""

        with patch.object(GeminiProvider, "stream_chat", _fail_stream):
            res = test_client.post(
                "/api/chat/stream",
                json={"message": "Hello", "provider": "cloud", "cloud_consent": True},
            )
        assert res.status_code == 200
        assert '"fallback_available": true' in res.text
        assert '"error_code": "timeout"' in res.text
