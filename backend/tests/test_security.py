def test_rejects_invalid_url_scheme(test_client):
    res = test_client.post(
        "/api/content",
        json={
            "title": "Bad URL",
            "text": "Testing URL validation",
            "source_url": "javascript:alert(1)",
            "platform": "Web",
        },
    )
    assert res.status_code == 422


def test_rejects_unsupported_upload_extension(test_client):
    res = test_client.post(
        "/api/content/upload",
        files={"file": ("malware.exe", b"MZ\x90\x00", "application/octet-stream")},
    )
    assert res.status_code == 400


def test_path_traversal_filename_sanitized(test_client):
    res = test_client.post(
        "/api/content/upload",
        files={"file": ("../../secret.txt", b"Safe local note content", "text/plain")},
    )
    assert res.status_code == 200
    assert res.json()["content"]["title"] == "secret.txt"


def test_conversation_crud_and_persistence(test_client):
    c = test_client.post("/api/conversations", json={"title": "Initial Chat"})
    assert c.status_code == 200
    cid = c.json()["id"]

    r = test_client.patch(f"/api/conversations/{cid}", json={"title": "Renamed Chat"})
    assert r.status_code == 200
    assert r.json()["title"] == "Renamed Chat"

    search = test_client.get("/api/conversations", params={"q": "Renamed"})
    assert search.status_code == 200
    assert len(search.json()) == 1

    d = test_client.delete(f"/api/conversations/{cid}")
    assert d.status_code == 200
