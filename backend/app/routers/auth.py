"""Multi-user authentication, profile management, and user data export routes."""

import json
import re
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import (
    SESSION_COOKIE_NAME,
    _hash_session_token,
    check_brute_force,
    clear_login_failures,
    create_user_session,
    hash_password,
    record_login_failure,
    resolve_session_user,
    verify_password,
)
from app.config import settings
from app.database import get_db
from app.email_service import send_auth_email
from app.models import AuthToken, Conversation, Intention, SavedContent, User, UserSession

router = APIRouter(prefix="/api/auth", tags=["auth"])

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=8, max_length=128)
    display_name: str = Field(default="", max_length=120)


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)


class ProfileUpdateRequest(BaseModel):
    display_name: str = Field(..., min_length=1, max_length=120)


class ForgotPasswordRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=254)


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=16, max_length=256)
    new_password: str = Field(..., min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str = Field(..., min_length=16, max_length=256)


def _set_session_cookie(response: Response, raw_token: str) -> None:
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=settings.session_ttl_hours * 3600,
        path="/",
    )


def _clear_session_cookie(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
    )


def _user_summary(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "display_name": user.display_name or user.email.split("@", 1)[0],
        "email_verified": bool(user.email_verified),
        "daily_cloud_requests": user.daily_cloud_requests,
        "daily_cloud_limit": settings.daily_cloud_request_limit,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def _issue_auth_token(db: Session, user: User, purpose: str, ttl_minutes: int) -> str:
    raw = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)
    db.add(
        AuthToken(
            user_id=user.id,
            purpose=purpose,
            token_hash=_hash_session_token(raw),
            expires_at=expires_at,
        )
    )
    db.commit()
    return raw


def _consume_auth_token(db: Session, raw_token: str, purpose: str) -> AuthToken | None:
    token_hash = _hash_session_token(raw_token.strip())
    rec = (
        db.query(AuthToken)
        .filter(AuthToken.token_hash == token_hash, AuthToken.purpose == purpose)
        .first()
    )
    if not rec or rec.used_at is not None:
        return None
    exp = rec.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp <= datetime.now(timezone.utc):
        return None
    rec.used_at = datetime.now(timezone.utc)
    return rec


@router.get("/me")
def get_auth_status(request: Request, response: Response, db: Session = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    user, _ = resolve_session_user(request, db)
    return {
        "authenticated": user is not None,
        "require_auth": settings.effective_require_auth,
        "runtime_mode": settings.runtime_mode,
        "user": _user_summary(user) if user else None,
    }


@router.post("/register")
def register(payload: RegisterRequest, response: Response, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if not EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(
        email=email,
        display_name=(payload.display_name or "").strip()[:120] or email.split("@", 1)[0],
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    raw_token, _ = create_user_session(db, user)
    _set_session_cookie(response, raw_token)
    return {"user": _user_summary(user)}


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    client_ip = request.client.host if request.client else "unknown"
    rate_key = f"{client_ip}:{email}"
    check_brute_force(rate_key)

    user = db.query(User).filter(User.email == email, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        record_login_failure(rate_key)
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    clear_login_failures(rate_key)
    raw_token, _ = create_user_session(db, user)
    _set_session_cookie(response, raw_token)
    return {"user": _user_summary(user)}


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    _, sess = resolve_session_user(request, db)
    if sess is not None:
        sess.revoked_at = datetime.now(timezone.utc)
        db.commit()
    _clear_session_cookie(response)
    return {"logged_out": True}


@router.post("/logout-all")
def logout_all_devices(request: Request, response: Response, db: Session = Depends(get_db)):
    user, _ = resolve_session_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    now = datetime.now(timezone.utc)
    db.query(UserSession).filter(
        UserSession.user_id == user.id, UserSession.revoked_at.is_(None)
    ).update({"revoked_at": now}, synchronize_session=False)
    db.commit()
    _clear_session_cookie(response)
    return {"logged_out_all": True}


@router.post("/request-verification")
def request_email_verification(request: Request, db: Session = Depends(get_db)):
    user, _ = resolve_session_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    client_ip = request.client.host if request.client else "unknown"
    check_brute_force(f"verify:{client_ip}:{user.email}")
    record_login_failure(f"verify:{client_ip}:{user.email}")

    raw_tok = _issue_auth_token(db, user, "email_verify", ttl_minutes=24 * 60)
    delivery = send_auth_email(
        user.email,
        "Verify your SIM AI email",
        f"Use this single-use verification token: {raw_tok}",
        token=raw_tok,
        purpose="email_verify",
    )
    return {"sent": True, "delivery": delivery}


@router.post("/verify-email")
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    rec = _consume_auth_token(db, payload.token, "email_verify")
    if not rec:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token.")
    user = db.query(User).filter(User.id == rec.user_id, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token.")
    user.email_verified = True
    user.email_verified_at = datetime.now(timezone.utc)
    db.commit()
    return {"verified": True}


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    client_ip = request.client.host if request.client else "unknown"
    rate_key = f"reset:{client_ip}:{email}"
    check_brute_force(rate_key)
    record_login_failure(rate_key)

    user = db.query(User).filter(User.email == email, User.is_active.is_(True)).first()
    if user:
        raw_tok = _issue_auth_token(db, user, "password_reset", ttl_minutes=30)
        send_auth_email(
            user.email,
            "SIM AI Password Reset",
            f"Use this single-use password reset token within 30 minutes: {raw_tok}",
            token=raw_tok,
            purpose="password_reset",
        )
    return {"message": "If an account exists for that email, reset instructions have been sent."}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, response: Response, db: Session = Depends(get_db)):
    rec = _consume_auth_token(db, payload.token, "password_reset")
    if not rec:
        raise HTTPException(status_code=400, detail="Invalid or expired password reset token.")
    user = db.query(User).filter(User.id == rec.user_id, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired password reset token.")

    user.password_hash = hash_password(payload.new_password)
    now = datetime.now(timezone.utc)
    # Invalidate all existing sessions across all devices on password reset
    db.query(UserSession).filter(
        UserSession.user_id == user.id, UserSession.revoked_at.is_(None)
    ).update({"revoked_at": now}, synchronize_session=False)
    db.commit()
    response.delete_cookie(SESSION_COOKIE_NAME, path="/")
    return {"reset": True}


@router.patch("/me")
def update_profile(payload: ProfileUpdateRequest, request: Request, db: Session = Depends(get_db)):
    user, _ = resolve_session_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    user.display_name = payload.display_name.strip()[:120]
    db.commit()
    db.refresh(user)
    return {"user": _user_summary(user)}


@router.delete("/me")
def delete_account(request: Request, response: Response, db: Session = Depends(get_db)):
    user, _ = resolve_session_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    db.query(UserSession).filter(UserSession.user_id == user.id).delete(synchronize_session=False)
    db.delete(user)
    db.commit()
    response.delete_cookie(SESSION_COOKIE_NAME, path="/")
    return {"deleted": True}


@router.get("/export")
def export_user_data(request: Request, db: Session = Depends(get_db)):
    user, _ = resolve_session_user(request, db)
    if settings.effective_require_auth and not user:
        raise HTTPException(status_code=401, detail="Authentication required.")
    owner_id = user.id if user else None
    owner_filter = lambda col: (col == owner_id) if owner_id is not None else col.is_(None)

    convs = db.query(Conversation).filter(owner_filter(Conversation.user_id)).all()
    contents = db.query(SavedContent).filter(owner_filter(SavedContent.user_id)).all()
    goals = db.query(Intention).filter(owner_filter(Intention.user_id)).all()
    return {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "note": "SIM Shield data is ephemeral and never included in exports.",
        "conversations": [
            {
                "id": c.id,
                "title": c.title,
                "is_pinned": c.is_pinned,
                "messages": [
                    {"role": m.role, "content": m.content, "created_at": m.created_at.isoformat()}
                    for m in c.messages
                ],
            }
            for c in convs
        ],
        "saved_contents": [
            {
                "id": s.id,
                "title": s.title,
                "text": s.text,
                "source_url": s.source_url,
                "platform": s.platform,
            }
            for s in contents
        ],
        "goals": [
            {
                "id": g.id,
                "title": g.title,
                "goal": g.goal,
                "constraints": json.loads(g.constraints_json or "[]"),
                "status": g.status,
            }
            for g in goals
        ],
    }
