"""Ollama HTTPX client for streaming SSE chat and structured JSON reasoning."""

import json
import logging
from typing import Any, AsyncGenerator
import httpx

from app.config import settings
from app.engines.llm_scheduler import DEFAULT_CPU_THREADS, LLM_INFERENCE_SEMAPHORE

logger = logging.getLogger(__name__)


async def check_ollama_status(base_url: str | None = None) -> tuple[bool, list[str]]:
    url = (base_url or settings.ollama_base_url).rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=3.0, trust_env=False) as client:
            resp = await client.get(f"{url}/api/tags")
            resp.raise_for_status()
            data = resp.json()
            models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
            return True, models
    except Exception as exc:
        logger.warning("Ollama health check failed: %s", exc)
        return False, []


async def stream_ollama_chat(
    messages: list[dict[str, str]],
    model: str | None = None,
    temperature: float = 0.3,
    base_url: str | None = None,
) -> AsyncGenerator[str, None]:
    url = (base_url or settings.ollama_base_url).rstrip("/")
    target_model = model or settings.default_model
    payload = {
        "model": target_model,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": temperature,
            "num_ctx": 2048,
            "num_predict": 260,
            "num_thread": DEFAULT_CPU_THREADS,
        },
    }
    timeout = httpx.Timeout(settings.ollama_timeout_seconds, connect=5.0)
    async with LLM_INFERENCE_SEMAPHORE:
        async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
            async with client.stream("POST", f"{url}/api/chat", json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    msg = chunk.get("message") or {}
                    token = msg.get("content", "")
                    if token:
                        yield token
                    if chunk.get("done"):
                        break


async def complete_ollama_chat(
    messages: list[dict[str, str]],
    model: str | None = None,
    temperature: float = 0.3,
    base_url: str | None = None,
) -> str:
    parts: list[str] = []
    async for token in stream_ollama_chat(
        messages=messages, model=model, temperature=temperature, base_url=base_url
    ):
        parts.append(token)
    return "".join(parts)


async def generate_structured_json(
    prompt: str,
    model: str | None = None,
    base_url: str | None = None,
) -> dict[str, Any] | None:
    """Request structured JSON from Ollama and parse it safely."""
    url = (base_url or settings.ollama_base_url).rstrip("/")
    target_model = model or settings.default_model
    payload = {
        "model": target_model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict JSON analyzer. Return ONLY valid JSON without markdown fences or commentary."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.1, "num_thread": DEFAULT_CPU_THREADS},
    }
    try:
        async with LLM_INFERENCE_SEMAPHORE:
            async with httpx.AsyncClient(timeout=20.0, trust_env=False) as client:
                resp = await client.post(f"{url}/api/chat", json=payload)
                resp.raise_for_status()
                data = resp.json()
                raw = (data.get("message") or {}).get("content", "").strip()
                return json.loads(raw)
    except Exception as exc:
        logger.debug("Structured JSON call fallback: %s", exc)
        return None
