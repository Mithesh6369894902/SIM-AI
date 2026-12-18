"""Configurable email delivery service with mock outbox for local tests (never sends real emails in tests)."""

import os
from collections import deque
from dataclasses import dataclass

_MOCK_OUTBOX: deque["EmailMessage"] = deque(maxlen=50)


@dataclass
class EmailMessage:
    to_email: str
    subject: str
    body_text: str
    token: str
    purpose: str


def is_email_configured() -> bool:
    provider = os.getenv("EMAIL_PROVIDER", "mock").strip().lower()
    if provider == "mock":
        return False  # Production email credentials not configured
    return bool(os.getenv("SMTP_HOST", "").strip())


def send_auth_email(to_email: str, subject: str, body_text: str, *, token: str, purpose: str) -> dict:
    provider = os.getenv("EMAIL_PROVIDER", "mock").strip().lower()
    if provider == "mock" or not os.getenv("SMTP_HOST", "").strip():
        _MOCK_OUTBOX.append(
            EmailMessage(
                to_email=to_email,
                subject=subject,
                body_text=body_text,
                token=token,
                purpose=purpose,
            )
        )
        return {"delivered": False, "mode": "mock", "note": "Email delivery requires production SMTP credentials."}

    # Production SMTP hook (only executed when SMTP_HOST is explicitly configured)
    import smtplib
    from email.message import EmailMessage as PyEmailMessage

    msg = PyEmailMessage()
    msg["Subject"] = subject
    msg["From"] = os.getenv("SMTP_FROM", "noreply@sim-ai.local")
    msg["To"] = to_email
    msg.set_content(body_text)

    host = os.getenv("SMTP_HOST", "")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER", "")
    password = os.getenv("SMTP_PASSWORD", "")
    with smtplib.SMTP(host, port, timeout=15) as server:
        server.starttls()
        if user and password:
            server.login(user, password)
        server.send_message(msg)
    return {"delivered": True, "mode": "smtp"}


def get_mock_outbox() -> list[EmailMessage]:
    return list(_MOCK_OUTBOX)


def clear_mock_outbox() -> None:
    _MOCK_OUTBOX.clear()
