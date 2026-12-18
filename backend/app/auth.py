"""Multi-user authentication, PBKDF2 password hashing, and session isolation."""

import hashlib
import hmac
import secrets
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User, UserSession

SESSION_COOKIE_NAME = "sim_session"
PBKDF2_ITERATIONS = 260_000

_LOGIN_FAILURES: dict[str, deque[float]] = {}
_BRUTE_FORCE_WINDOW_S = 300.0
_BRUTE_FORCE_MAX_ATTEMPTS = 10


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str | None) -> bool:
    if not stored_hash:
        return False
    try:
        scheme, iter_str, salt_hex, dk_hex = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(dk_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def _hash_session_token(raw_token: str) -> str:
    return hmac.new(
        settings.effective_auth_secret.encode("utf-8"),
        raw_token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def check_brute_force(key: str) -> None:
    now = time.monotonic()
    q = _LOGIN_FAILURES.setdefault(key, deque())
    while q and now - q[0] > _BRUTE_FORCE_WINDOW_S:
        q.popleft()
    if len(q) >= _BRUTE_FORCE_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many failed sign-in attempts. Please wait a few minutes and try again.",
        )


def record_login_failure(key: str) -> None:
    q = _LOGIN_FAILURES.setdefault(key, deque())
    q.append(time.monotonic())


def clear_login_failures(key: str) -> None:
    _LOGIN_FAILURES.pop(key, None)


def add_session_to_db(db: Session, user: User) -> tuple[str, datetime]:
    """Attach a new UserSession to the active transaction without committing prematurely."""
    raw_token = secrets.token_urlsafe(36)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.session_ttl_hours)
    sess = UserSession(
        user_id=user.id,
        token_hash=_hash_session_token(raw_token),
        expires_at=expires_at,
    )
    db.add(sess)
    return raw_token, expires_at


def create_user_session(db: Session, user: User) -> tuple[str, datetime]:
    raw_token, expires_at = add_session_to_db(db, user)
    db.commit()
    return raw_token, expires_at


def _extract_raw_token(request: Request) -> str | None:
    cookie_tok = request.cookies.get(SESSION_COOKIE_NAME)
    if cookie_tok:
        return cookie_tok.strip()
    auth_header = request.headers.get("authorization", "")
    if auth_header.lower().startswith("bearer "):
        tok = auth_header[7:].strip()
        if tok:
            return tok
    return None


def resolve_session_user(request: Request, db: Session) -> tuple[User | None, UserSession | None]:
    raw_token = _extract_raw_token(request)
    if not raw_token:
        return None, None
    token_hash = _hash_session_token(raw_token)
    sess = db.query(UserSession).filter(UserSession.token_hash == token_hash).first()
    if not sess or sess.revoked_at is not None:
        return None, None
    expires_at = sess.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        return None, None
    user = db.query(User).filter(User.id == sess.user_id, User.is_active.is_(True)).first()
    if not user:
        return None, None
    return user, sess


def get_optional_user(
    request: Request, db: Session = Depends(get_db)
) -> User | None:
    user, _ = resolve_session_user(request, db)
    return user


def owner_filter(column, owner_id: int | None):
    return (column == owner_id) if owner_id is not None else column.is_(None)


def get_active_owner_id(
    request: Request, db: Session = Depends(get_db)
) -> int | None:
    """Return authenticated user_id, enforce 401 when auth is required, or None in anonymous local mode."""
    user, _ = resolve_session_user(request, db)
    if user is not None:
        return user.id
    if settings.effective_require_auth:
        raise HTTPException(status_code=401, detail="Authentication required.")
    return None
