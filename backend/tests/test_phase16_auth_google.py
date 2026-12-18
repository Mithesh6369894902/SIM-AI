"""Phase 16 tests: atomic registration, rollback, and Google OAuth 2.0 PKCE + OIDC flow."""

from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qs, urlparse

from app.config import settings
from app.database import get_db
from app.main import app
from app.models import OAuthState, User


def test_registration_atomic_rollback_on_session_failure(test_client, monkeypatch):
    def broken_session(*args, **kwargs):
        raise RuntimeError("Simulated DB session failure")

    monkeypatch.setattr("app.routers.auth.add_session_to_db", broken_session)
    res = test_client.post(
        "/api/auth/register",
        json={"email": "rollback@example.com", "password": "StrongPassword123!", "display_name": "Rollback"},
    )
    assert res.status_code == 500
    assert "Registration could not be completed" in res.json()["detail"]

    # Confirm no partial user was committed
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    try:
        assert db.query(User).filter(User.email == "rollback@example.com").first() is None
    finally:
        db_gen.close()


def test_google_oauth_lifecycle_cancellation_and_collision(test_client, monkeypatch):
    monkeypatch.setattr(settings, "runtime_mode", "cloud")
    monkeypatch.setattr(settings, "require_auth", True)

    # 1. Disabled when credentials missing
    monkeypatch.setattr(settings, "google_client_id", "")
    monkeypatch.setattr(settings, "google_client_secret", "")
    assert test_client.get("/api/auth/google/status").json()["enabled"] is False
    assert test_client.get("/api/auth/google/start", follow_redirects=False).status_code == 503

    # 2. Enabled with synthetic credentials
    monkeypatch.setattr(settings, "google_client_id", "test-client-id.apps.googleusercontent.com")
    monkeypatch.setattr(settings, "google_client_secret", "test-client-secret")
    monkeypatch.setattr(settings, "frontend_origin", "https://sim-ai-shield.vercel.app")
    assert test_client.get("/api/auth/google/status").json()["enabled"] is True

    # 3. Start OAuth -> 302 with PKCE S256, state, nonce
    start_res = test_client.get("/api/auth/google/start", follow_redirects=False)
    assert start_res.status_code == 302
    loc = start_res.headers["location"]
    assert loc.startswith("https://accounts.google.com/o/oauth2/v2/auth?")
    qs = parse_qs(urlparse(loc).query)
    assert qs["code_challenge_method"] == ["S256"]
    assert qs["redirect_uri"] == ["https://sim-ai-shield.vercel.app/api/auth/google/callback"]
    state_val = qs["state"][0]
    nonce_val = qs["nonce"][0]

    # 4. Cancellation redirects cleanly
    cancel_res = test_client.get("/api/auth/google/callback?error=access_denied", follow_redirects=False)
    assert cancel_res.status_code == 302
    assert "auth_error=google_cancelled" in cancel_res.headers["location"]

    # 5. Mock token exchange & OIDC verification for new Google user
    async def mock_exchange(*, code, code_verifier, redirect_uri):
        assert code == "auth-code-1"
        assert len(code_verifier) > 20
        return {"id_token": "mock.jwt.token"}

    def mock_verify(id_token_jwt, *, expected_nonce):
        assert expected_nonce == nonce_val
        return {"sub": "google-sub-12345", "email": "googleuser@example.com", "name": "Google User"}

    monkeypatch.setattr("app.routers.auth.exchange_code_for_tokens", mock_exchange)
    monkeypatch.setattr("app.routers.auth.verify_google_id_token", mock_verify)

    cb_res = test_client.get(
        f"/api/auth/google/callback?code=auth-code-1&state={state_val}",
        follow_redirects=False,
    )
    assert cb_res.status_code == 302
    assert cb_res.headers["location"] == "https://sim-ai-shield.vercel.app/"
    assert "sim_session=" in cb_res.headers.get("set-cookie", "")

    me = test_client.get("/api/auth/me").json()
    assert me["authenticated"] is True
    assert me["user"]["email"] == "googleuser@example.com"
    assert me["user"]["auth_provider"] == "google"

    # 6. Reused state rejected
    reuse_res = test_client.get(
        f"/api/auth/google/callback?code=auth-code-1&state={state_val}",
        follow_redirects=False,
    )
    assert reuse_res.status_code == 302
    assert "auth_error=google_invalid_state" in reuse_res.headers["location"]

    # 7. Returning Google user logs into same account (no duplicate)
    start2 = test_client.get("/api/auth/google/start", follow_redirects=False)
    qs2 = parse_qs(urlparse(start2.headers["location"]).query)
    state2, nonce2 = qs2["state"][0], qs2["nonce"][0]

    def mock_verify2(id_token_jwt, *, expected_nonce):
        assert expected_nonce == nonce2
        return {"sub": "google-sub-12345", "email": "googleuser@example.com", "name": "Google User"}

    monkeypatch.setattr("app.routers.auth.verify_google_id_token", mock_verify2)
    cb2 = test_client.get(
        f"/api/auth/google/callback?code=auth-code-1&state={state2}",
        follow_redirects=False,
    )
    assert cb2.status_code == 302
    assert cb2.headers["location"] == "https://sim-ai-shield.vercel.app/"

    # 8. Existing password account email collision NEVER auto-merges
    test_client.post("/api/auth/logout")
    assert (
        test_client.post(
            "/api/auth/register",
            json={"email": "pwuser@example.com", "password": "Password1234!"},
        ).status_code
        == 200
    )
    test_client.post("/api/auth/logout")

    start3 = test_client.get("/api/auth/google/start", follow_redirects=False)
    qs3 = parse_qs(urlparse(start3.headers["location"]).query)
    state3, nonce3 = qs3["state"][0], qs3["nonce"][0]

    def mock_verify_collision(id_token_jwt, *, expected_nonce):
        return {"sub": "google-sub-99999", "email": "pwuser@example.com", "name": "Collision"}

    monkeypatch.setattr("app.routers.auth.verify_google_id_token", mock_verify_collision)
    cb3 = test_client.get(
        f"/api/auth/google/callback?code=auth-code-1&state={state3}",
        follow_redirects=False,
    )
    assert cb3.status_code == 302
    assert "auth_error=account_exists_password" in cb3.headers["location"]

    # 9. Expired OAuth state rejected
    start4 = test_client.get("/api/auth/google/start", follow_redirects=False)
    state4 = parse_qs(urlparse(start4.headers["location"]).query)["state"][0]
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    try:
        rec = db.query(OAuthState).order_by(OAuthState.id.desc()).first()
        rec.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        db.commit()
    finally:
        db_gen.close()

    cb4 = test_client.get(
        f"/api/auth/google/callback?code=auth-code-1&state={state4}",
        follow_redirects=False,
    )
    assert cb4.status_code == 302
    assert "auth_error=google_expired_state" in cb4.headers["location"]
