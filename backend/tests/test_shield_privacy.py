import asyncio
import logging
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.engines import shield_session
from app.engines.embeddings import embedding_engine
from app.main import app


BACKEND_APP_DIR = Path(__file__).resolve().parents[1] / "app"


def _get_token(client: TestClient) -> str:
    res = client.get("/api/shield/token")
    assert res.status_code == 200
    assert "no-store" in res.headers.get("cache-control", "")
    assert res.headers.get("referrer-policy") == "no-referrer"
    assert res.headers.get("x-content-type-options") == "nosniff"
    return res.json()["token"]


def test_shield_module_isolation_from_standard_db_and_faiss():
    for rel in (
        "routers/shield.py",
        "engines/shield_privacy.py",
        "engines/shield_session.py",
        "schemas_shield.py",
    ):
        text = (BACKEND_APP_DIR / rel).read_text(encoding="utf-8")
        for forbidden in ("SessionLocal", "get_db", "SavedContent", "embedding_engine", "orchestrator"):
            assert forbidden not in text, f"{forbidden} must not be imported in {rel}"


def test_shield_status_and_explain_available(test_client: TestClient):
    shield_session.clear_session_tokens()
    st = test_client.get("/api/shield/status")
    assert st.status_code == 200
    data = st.json()
    assert data["available"] is True
    assert data["persistence_disabled"] is True
    assert data["explain_available"] is True


def test_shield_csrf_origin_and_host_enforcement(test_client: TestClient):
    shield_session.clear_session_tokens()
    # Missing token -> 403
    r1 = test_client.post("/api/shield/analyze", json={"text": "hello"})
    assert r1.status_code == 403

    # Invalid token -> 403
    r2 = test_client.post(
        "/api/shield/analyze",
        json={"text": "hello"},
        headers={"X-Shield": "invalid-token", "Origin": "http://127.0.0.1:5173"},
    )
    assert r2.status_code == 403

    # Unauthorized origin -> 403
    tok = _get_token(test_client)
    r3 = test_client.post(
        "/api/shield/analyze",
        json={"text": "hello"},
        headers={"X-Shield": tok, "Origin": "https://evil.example.com"},
    )
    assert r3.status_code == 403

    # Unauthorized host -> 403
    r4 = test_client.get("/api/shield/status", headers={"Host": "evil.example.com"})
    assert r4.status_code == 403


def test_shield_invalid_content_type_and_oversized_input(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    bad_ct = test_client.post(
        "/api/shield/analyze",
        content="text=hello",
        headers={
            "X-Shield": tok,
            "Origin": "http://127.0.0.1:5173",
            "Content-Type": "text/plain",
        },
    )
    assert bad_ct.status_code == 415

    canary = "CANARY_OVERSIZE_9911"
    huge = canary + ("a" * 25000)
    oversize = test_client.post(
        "/api/shield/analyze",
        json={"text": huge},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert oversize.status_code == 422
    assert canary not in oversize.text


def test_shield_pii_masking_and_canary_absence(test_client: TestClient, caplog):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    canary_email = "canary_user_7744@example.test"
    canary_phone = "9876543210"
    canary_otp = "482910"
    canary_pan = "ABCDE1234F"
    canary_url = "https://example.test/reset?token=CANARY_TOK_5511"
    sample = (
        f"My name is Aarav Sharma and my email is {canary_email}.\n"
        f"Call me at {canary_phone} or OTP is {canary_otp}.\n"
        f"PAN {canary_pan}, Student ID STU-9981, studying at Crescent University.\n"
        f"I live at 42 MG Road near Metro Station. Link: {canary_url}"
    )

    with caplog.at_level(logging.DEBUG):
        with patch.object(embedding_engine, "embed_text", side_effect=AssertionError("FAISS/embed called!")):
            with patch.object(httpx.AsyncClient, "post", side_effect=AssertionError("Outbound HTTP called!")):
                res = test_client.post(
                    "/api/shield/analyze",
                    json={"text": sample, "include_masked_text": True},
                    headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
                )

    assert res.status_code == 200
    body = res.json()
    assert body["total_redactions"] >= 6
    masked = body["masked_text"]
    for canary in (canary_email, canary_phone, canary_otp, canary_pan, "CANARY_TOK_5511"):
        assert canary not in masked
        assert canary not in res.text
        assert canary not in caplog.text

    # Verify zero writes to SQLite standard tables
    convs = test_client.get("/api/conversations").json()
    contents = test_client.get("/api/content").json()
    dash = test_client.get("/api/dashboard").json()
    assert convs == []
    assert contents == []
    assert dash["total_stored_content"] == 0


def test_shield_benign_message_and_timeout_error_sanitization(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    benign = test_client.post(
        "/api/shield/analyze",
        json={"text": "Hello friend, how was your weekend?"},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert benign.status_code == 200
    assert benign.json()["total_redactions"] == 0

    canary_err = "CANARY_TIMEOUT_SECRET_8822"
    async def _raise_timeout(coro, *args, **kwargs):
        coro.close()
        raise asyncio.TimeoutError()

    with patch("app.routers.shield.asyncio.wait_for", side_effect=_raise_timeout):
        timeout_res = test_client.post(
            "/api/shield/analyze",
            json={"text": canary_err},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
    assert timeout_res.status_code == 504
    assert canary_err not in timeout_res.text

    async def _raise_runtime(coro, *args, **kwargs):
        coro.close()
        raise RuntimeError(canary_err)

    with patch("app.routers.shield.asyncio.wait_for", side_effect=_raise_runtime):
        err_res = test_client.post(
            "/api/shield/analyze",
            json={"text": canary_err},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
    assert err_res.status_code == 500
    assert canary_err not in err_res.text


def test_shield_expired_token_rejected(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)
    # Force expiry
    shield_session._TOKENS[tok] = 0.0
    res = test_client.post(
        "/api/shield/analyze",
        json={"text": "test"},
        headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
    )
    assert res.status_code == 403
