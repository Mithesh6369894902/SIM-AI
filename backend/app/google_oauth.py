"""Google OAuth 2.0 + OpenID Connect (PKCE S256, state, nonce, and ID token verification)."""

import base64
import hashlib
import hmac
import secrets
from urllib.parse import urlencode
import httpx
from fastapi import Request
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from app.config import settings

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
VALID_ISSUERS = {"https://accounts.google.com", "accounts.google.com"}


def is_google_oauth_enabled() -> bool:
    return bool(settings.google_client_id.strip() and settings.google_client_secret.strip())


def resolve_google_redirect_uri(request: Request) -> str:
    if settings.google_redirect_uri.strip():
        return settings.google_redirect_uri.strip()
    if settings.frontend_origin.strip():
        first_origin = settings.frontend_origin.split(",")[0].strip().rstrip("/")
        if first_origin:
            return f"{first_origin}/api/auth/google/callback"
    return f"{str(request.base_url).rstrip('/')}/api/auth/google/callback"


def resolve_frontend_redirect_base(request: Request) -> str:
    if settings.frontend_origin.strip():
        first_origin = settings.frontend_origin.split(",")[0].strip().rstrip("/")
        if first_origin:
            return first_origin
    return str(request.base_url).rstrip("/")


def generate_pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def build_google_authorize_url(*, redirect_uri: str, state: str, nonce: str, code_challenge: str) -> str:
    params = {
        "client_id": settings.google_client_id.strip(),
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "nonce": nonce,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
        "prompt": "select_account",
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


async def exchange_code_for_tokens(*, code: str, code_verifier: str, redirect_uri: str) -> dict:
    async with httpx.AsyncClient(timeout=15.0) as client:
        res = await client.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id": settings.google_client_id.strip(),
                "client_secret": settings.google_client_secret.strip(),
                "code": code,
                "code_verifier": code_verifier,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            },
        )
    if res.status_code != 200:
        raise ValueError("Google authorization exchange failed.")
    return res.json()


def verify_google_id_token(id_token_jwt: str, *, expected_nonce: str) -> dict:
    claims = google_id_token.verify_oauth2_token(
        id_token_jwt,
        google_requests.Request(),
        settings.google_client_id.strip(),
    )
    if claims.get("iss") not in VALID_ISSUERS:
        raise ValueError("Invalid Google token issuer.")
    if not hmac.compare_digest(str(claims.get("nonce") or ""), expected_nonce):
        raise ValueError("Invalid OIDC nonce.")
    if claims.get("email_verified") is not True:
        raise ValueError("Google email address is not verified.")
    sub = str(claims.get("sub") or "").strip()
    email = str(claims.get("email") or "").strip().lower()
    if not sub or not email:
        raise ValueError("Missing Google identity fields.")
    return {
        "sub": sub,
        "email": email,
        "name": str(claims.get("name") or email.split("@", 1)[0]).strip()[:120],
    }
