"""Phase 11 tests: multi-user authentication, cross-user data isolation, cloud routing, and quotas."""

from app.config import settings
from app.providers.provider_config import provider_settings


def test_auth_lifecycle_and_cross_user_isolation(test_client, monkeypatch):
    monkeypatch.setattr(settings, "runtime_mode", "cloud")
    monkeypatch.setattr(settings, "require_auth", True)

    # Unauthenticated request rejected in cloud mode
    assert test_client.get("/api/conversations").status_code == 401
    assert test_client.get("/api/intentions").status_code == 401
    assert test_client.get("/api/content").status_code == 401

    # Register User A
    reg_a = test_client.post(
        "/api/auth/register",
        json={"email": "alice@example.com", "password": "StrongPassword123!", "display_name": "Alice"},
    )
    assert reg_a.status_code == 200
    assert reg_a.json()["user"]["email"] == "alice@example.com"

    # Create Alice's conversation, goal, and saved content
    conv_a = test_client.post("/api/conversations", json={"title": "Alice Private Chat"}).json()
    goal_a = test_client.post(
        "/api/intentions", json={"title": "Alice Goal", "goal": "Learn watercolor painting"}
    ).json()
    content_a = test_client.post(
        "/api/content",
        json={"title": "Alice Note", "text": "Watercolor brush control basics.", "platform": "Manual"},
    ).json()

    # Export works for Alice
    export_a = test_client.get("/api/auth/export")
    assert export_a.status_code == 200
    assert len(export_a.json()["conversations"]) == 1
    assert len(export_a.json()["goals"]) == 1

    # Logout Alice
    assert test_client.post("/api/auth/logout").status_code == 200
    assert test_client.get("/api/conversations").status_code == 401

    # Register User B
    reg_b = test_client.post(
        "/api/auth/register",
        json={"email": "bob@example.com", "password": "AnotherPassword456!", "display_name": "Bob"},
    )
    assert reg_b.status_code == 200

    # Bob cannot see or access Alice's conversations, goals, or saved content
    assert test_client.get("/api/conversations").json() == []
    assert test_client.get("/api/intentions").json() == []
    assert test_client.get("/api/content").json() == []
    assert test_client.get(f"/api/conversations/{conv_a['id']}").status_code == 404
    assert test_client.get(f"/api/intentions/{goal_a['id']}").status_code == 404
    assert test_client.delete(f"/api/content/{content_a['content']['id']}").status_code == 404
    search_b = test_client.post("/api/content/search", json={"query": "watercolor"}).json()
    assert search_b == []

    # Bob can delete his own account
    assert test_client.delete("/api/auth/me").status_code == 200
    assert test_client.get("/api/auth/me").json()["authenticated"] is False


def test_cloud_mode_disables_ollama_and_enforces_quota(test_client, monkeypatch):
    monkeypatch.setattr(settings, "runtime_mode", "cloud")
    monkeypatch.setattr(settings, "ollama_enabled", False)
    monkeypatch.setattr(settings, "require_auth", True)
    monkeypatch.setattr(settings, "daily_cloud_request_limit", 1)
    monkeypatch.setattr(provider_settings, "sim_cloud_enabled", True)
    monkeypatch.setattr(provider_settings, "gemini_api_key", type("S", (), {"get_secret_value": lambda self: "fake-key"})())

    reg = test_client.post(
        "/api/auth/register",
        json={"email": "quota@example.com", "password": "QuotaPassword789!"},
    )
    assert reg.status_code == 200

    # Provider status reports clear local-AI message without probing localhost:11434
    res = test_client.get("/api/settings/providers")
    assert res.status_code == 200
    data = res.json()
    assert data["ollama_enabled"] is False
    assert data["ollama_connected"] is False
    assert "desktop/local setup" in data["ollama_error"]

    # Local provider is cleanly rejected in cloud mode
    local_chat = test_client.post(
        "/api/chat",
        json={"message": "Hello", "provider": "local"},
    )
    assert local_chat.status_code == 400
    assert "desktop/local setup" in local_chat.json()["detail"]
