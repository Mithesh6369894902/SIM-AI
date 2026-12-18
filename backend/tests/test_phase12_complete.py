"""Phase 12 tests: complete auth workflows, 3-user isolation, cloud fail-closed, and PostgreSQL DDL."""

from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.config import settings
from app.database import Base
from app.email_service import clear_mock_outbox, get_mock_outbox


def test_email_verification_password_reset_and_logout_all(test_client, monkeypatch):
    monkeypatch.setattr(settings, "runtime_mode", "cloud")
    monkeypatch.setattr(settings, "require_auth", True)
    clear_mock_outbox()

    # Register user
    r = test_client.post(
        "/api/auth/register",
        json={"email": "verify@example.com", "password": "InitialPassword123!"},
    )
    assert r.status_code == 200
    assert r.json()["user"]["email_verified"] is False

    # Request email verification (mock outbox)
    vr = test_client.post("/api/auth/request-verification")
    assert vr.status_code == 200
    outbox = get_mock_outbox()
    assert len(outbox) == 1
    verify_tok = outbox[0].token

    # Verify email (single-use)
    assert test_client.post("/api/auth/verify-email", json={"token": verify_tok}).status_code == 200
    assert test_client.post("/api/auth/verify-email", json={"token": verify_tok}).status_code == 400
    assert test_client.get("/api/auth/me").json()["user"]["email_verified"] is True

    # Logout all devices
    assert test_client.post("/api/auth/logout-all").status_code == 200
    assert test_client.get("/api/auth/me").json()["authenticated"] is False

    # Forgot password (anti-enumeration for unknown email too)
    clear_mock_outbox()
    assert (
        test_client.post("/api/auth/forgot-password", json={"email": "nonexistent@example.com"}).status_code
        == 200
    )
    assert len(get_mock_outbox()) == 0

    assert (
        test_client.post("/api/auth/forgot-password", json={"email": "verify@example.com"}).status_code
        == 200
    )
    assert len(get_mock_outbox()) == 1
    reset_tok = get_mock_outbox()[0].token

    # Reset password & confirm single-use + old password rejected
    assert (
        test_client.post(
            "/api/auth/reset-password",
            json={"token": reset_tok, "new_password": "NewStrongPassword456!"},
        ).status_code
        == 200
    )
    assert (
        test_client.post(
            "/api/auth/reset-password",
            json={"token": reset_tok, "new_password": "AnotherPassword789!"},
        ).status_code
        == 400
    )
    assert (
        test_client.post(
            "/api/auth/login",
            json={"email": "verify@example.com", "password": "InitialPassword123!"},
        ).status_code
        == 401
    )
    assert (
        test_client.post(
            "/api/auth/login",
            json={"email": "verify@example.com", "password": "NewStrongPassword456!"},
        ).status_code
        == 200
    )


def test_three_user_isolation_and_safe_account_deletion(test_client, monkeypatch):
    monkeypatch.setattr(settings, "runtime_mode", "cloud")
    monkeypatch.setattr(settings, "require_auth", True)

    def register_and_seed(email: str, label: str):
        assert test_client.post("/api/auth/register", json={"email": email, "password": "Password1234!"}).status_code == 200
        c = test_client.post("/api/conversations", json={"title": f"{label} Chat"}).json()
        g = test_client.post("/api/intentions", json={"title": f"{label} Goal", "goal": f"{label} objective"}).json()
        s = test_client.post("/api/content", json={"title": f"{label} Note", "text": f"{label} unique knowledge", "platform": "Manual"}).json()
        return c["id"], g["id"], s["content"]["id"]

    a_ids = register_and_seed("usera@example.com", "UserA")
    b_ids = register_and_seed("userb@example.com", "UserB")
    c_ids = register_and_seed("userc@example.com", "UserC")

    # Currently logged in as UserC: verify UserC sees ONLY UserC data (dashboard, graph, export)
    dash_c = test_client.get("/api/dashboard").json()
    assert dash_c["total_stored_content"] == 1
    assert dash_c["active_intentions"] == 1
    graph_c = test_client.get("/api/knowledge-graph").json()
    labels_c = " ".join(n["label"] for n in graph_c["nodes"])
    assert "UserC" in labels_c and "UserA" not in labels_c and "UserB" not in labels_c
    assert test_client.get(f"/api/conversations/{a_ids[0]}").status_code == 404
    assert test_client.get(f"/api/intentions/{b_ids[1]}").status_code == 404

    # Login as UserB and delete UserB's account
    assert test_client.post("/api/auth/login", json={"email": "userb@example.com", "password": "Password1234!"}).status_code == 200
    assert test_client.delete("/api/auth/me").status_code == 200

    # Login as UserA and verify UserA's data is completely intact
    assert test_client.post("/api/auth/login", json={"email": "usera@example.com", "password": "Password1234!"}).status_code == 200
    assert len(test_client.get("/api/conversations").json()) == 1
    assert test_client.get("/api/conversations").json()[0]["id"] == a_ids[0]


def test_cloud_production_fails_closed_when_config_missing(test_client, monkeypatch):
    monkeypatch.setattr(settings, "runtime_mode", "cloud")
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "database_url_raw", "")
    monkeypatch.setattr(settings, "auth_secret_key", "")
    ready = test_client.get("/api/ready")
    assert ready.status_code == 503
    assert "DATABASE_URL" in ready.json()["detail"]
    assert "AUTH_SECRET_KEY" in ready.json()["detail"]


def test_postgresql_ddl_compiles_for_all_tables():
    dialect = postgresql.dialect()
    table_names = set()
    for table in Base.metadata.sorted_tables:
        ddl = str(CreateTable(table).compile(dialect=dialect))
        assert "CREATE TABLE" in ddl
        table_names.add(table.name)
    assert {"users", "user_sessions", "auth_tokens", "conversations", "messages", "intentions", "saved_contents"}.issubset(table_names)
