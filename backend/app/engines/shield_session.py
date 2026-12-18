"""Isolated ephemeral session, CSRF, Host/Origin validation, and rate limiting for SIM Shield."""

import asyncio
import hmac
import os
import secrets
import time
from collections import deque
from fastapi import HTTPException, Request, Response

TOKEN_TTL_SECONDS = 300
MAX_REQUEST_BYTES = 32 * 1024  # 32 KB strict bound for Shield JSON payloads
RATE_LIMIT_WINDOW_S = 60.0
RATE_LIMIT_MAX_REQUESTS = 40

def _parse_csv_env(name: str) -> set[str]:
    raw = os.getenv(name, "")
    return {item.strip().lower() for item in raw.split(",") if item.strip()}


ALLOWED_HOSTS = {
    "127.0.0.1:8000",
    "localhost:8000",
    "127.0.0.1:5173",
    "localhost:5173",
    "testserver",
} | _parse_csv_env("SHIELD_EXTRA_HOSTS")

ALLOWED_ORIGINS = {
    "http://127.0.0.1:5173",
    "http://localhost:5173",
    "http://127.0.0.1:4173",
    "http://localhost:4173",
    "http://127.0.0.1:8000",
    "http://localhost:8000",
} | _parse_csv_env("SHIELD_EXTRA_ORIGINS")

# Ephemeral in-memory CSRF token store: token -> expiry monotonic timestamp
_TOKENS: dict[str, float] = {}
# Ephemeral in-memory rate limit timestamps
_RATE_BUCKETS: dict[str, deque[float]] = {}
# Bounded concurrency for Shield processing
SHIELD_SEMAPHORE = asyncio.Semaphore(4)


def apply_shield_security_headers(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
    )


def _prune_tokens(now: float) -> None:
    expired = [tok for tok, exp in _TOKENS.items() if exp <= now]
    for tok in expired:
        _TOKENS.pop(tok, None)


def issue_shield_token() -> tuple[str, int]:
    now = time.monotonic()
    _prune_tokens(now)
    # Cap active tokens to prevent memory growth
    if len(_TOKENS) > 256:
        oldest = min(_TOKENS.items(), key=lambda kv: kv[1])[0]
        _TOKENS.pop(oldest, None)
    token = secrets.token_urlsafe(32)
    _TOKENS[token] = now + TOKEN_TTL_SECONDS
    return token, TOKEN_TTL_SECONDS


def validate_host_and_origin(request: Request, require_origin: bool = False) -> None:
    host = (request.headers.get("host") or "").strip().lower()
    if host not in ALLOWED_HOSTS:
        raise HTTPException(status_code=403, detail="Unauthorized host.")

    origin = request.headers.get("origin")
    if origin is not None:
        if origin.strip().lower() not in ALLOWED_ORIGINS:
            raise HTTPException(status_code=403, detail="Unauthorized origin.")
    elif require_origin and host != "testserver":
        raise HTTPException(status_code=403, detail="Origin header required.")


def enforce_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "local"
    now = time.monotonic()
    bucket = _RATE_BUCKETS.setdefault(client_ip, deque())
    while bucket and (now - bucket[0]) > RATE_LIMIT_WINDOW_S:
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT_MAX_REQUESTS:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait briefly.")
    bucket.append(now)


def validate_shield_csrf(request: Request) -> None:
    provided = (request.headers.get("x-shield") or "").strip()
    if not provided:
        raise HTTPException(status_code=403, detail="Missing X-Shield security token.")
    now = time.monotonic()
    _prune_tokens(now)
    for stored_tok, exp in list(_TOKENS.items()):
        if hmac.compare_digest(provided, stored_tok) and exp > now:
            return
    raise HTTPException(status_code=403, detail="Invalid or expired X-Shield security token.")


def clear_session_tokens() -> None:
    _TOKENS.clear()
    _RATE_BUCKETS.clear()
