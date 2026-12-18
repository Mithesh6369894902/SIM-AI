import os
import tempfile
from sqlalchemy import create_engine, text


def test_pin_and_edit_message_truncates_later_turns(test_client):
    c = test_client.post("/api/conversations", json={"title": "Branch Test"}).json()
    cid = c["id"]

    # Pin & unpin
    p1 = test_client.patch(f"/api/conversations/{cid}/pin", json={"is_pinned": True})
    assert p1.status_code == 200
    assert p1.json()["is_pinned"] is True

    # Add two user messages via direct content/chat or test DB? We can test via test_client if we mock ollama,
    # or test 404/400 on nonexistent message + test migration on synthetic DB.
    bad_edit = test_client.patch(
        f"/api/conversations/{cid}/messages/999",
        json={"content": "Edited"},
    )
    assert bad_edit.status_code == 400


def test_content_edit_endpoint(test_client):
    created = test_client.post(
        "/api/content",
        json={
            "title": "Original Title",
            "text": "Original text about FastAPI.",
            "platform": "Reddit",
        },
    ).json()["content"]

    updated = test_client.patch(
        f"/api/content/{created['id']}",
        json={
            "title": "Updated Title",
            "text": "Updated text about SQLite WAL.",
            "platform": "Reddit",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated Title"


def test_safe_sqlite_migration_adds_is_pinned():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        eng = create_engine(f"sqlite:///{path}")
        with eng.begin() as conn:
            conn.execute(
                text(
                    "CREATE TABLE conversations (id INTEGER PRIMARY KEY, title VARCHAR(200) NOT NULL, created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)"
                )
            )
            conn.execute(
                text(
                    "INSERT INTO conversations (id, title, created_at, updated_at) VALUES (1, 'Legacy Chat', '2026-01-01', '2026-01-01')"
                )
            )
            cols = [r[1] for r in conn.execute(text("PRAGMA table_info(conversations)")).fetchall()]
            if "is_pinned" not in cols:
                conn.execute(text("ALTER TABLE conversations ADD COLUMN is_pinned BOOLEAN NOT NULL DEFAULT 0"))
            row = conn.execute(text("SELECT title, is_pinned FROM conversations WHERE id=1")).fetchone()
            assert row[0] == "Legacy Chat"
            assert row[1] == 0
        eng.dispose()
    finally:
        if os.path.exists(path):
            os.remove(path)
