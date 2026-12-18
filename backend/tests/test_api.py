def test_health_and_capabilities(test_client):
    res = test_client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["database_connected"] is True

    caps = test_client.get("/api/capabilities")
    assert caps.status_code == 200
    assert len(caps.json()) == 15


def test_content_crud_and_semantic_search(test_client):
    create_res = test_client.post(
        "/api/content",
        json={
            "title": "FastAPI Lifespan Pattern",
            "text": "Use asynccontextmanager lifespan in FastAPI to manage database and httpx clients cleanly.",
            "source_url": "https://example.com/fastapi-lifespan",
            "platform": "Reddit",
            "user_purpose": "Learn clean FastAPI startup and shutdown.",
        },
    )
    assert create_res.status_code == 200
    content_id = create_res.json()["content"]["id"]

    search_res = test_client.post(
        "/api/content/search",
        json={"query": "FastAPI startup database client", "top_k": 3},
    )
    assert search_res.status_code == 200
    hits = search_res.json()
    assert len(hits) >= 1
    assert hits[0]["content"]["id"] == content_id

    del_res = test_client.delete(f"/api/content/{content_id}")
    assert del_res.status_code == 200


def test_intention_lifecycle_and_outcome_closure(test_client):
    res = test_client.post(
        "/api/intentions",
        json={
            "title": "Build INTENTRA Demo",
            "goal": "Ship working local chatbot",
            "constraints": ["Local only"],
            "initial_requirements": [
                {"description": "Verify Ollama streaming", "category": "pending_action"}
            ],
        },
    )
    assert res.status_code == 200
    intent = res.json()
    intent_id = intent["id"]
    req_id = intent["requirements"][0]["id"]

    # Cannot jump to completed_with_verified_evidence without evidence
    bad_patch = test_client.patch(
        f"/api/intentions/{intent_id}",
        json={"status": "completed_with_verified_evidence"},
    )
    assert bad_patch.status_code == 400

    # Resolve requirement
    test_client.patch(
        f"/api/intentions/{intent_id}/requirements/{req_id}",
        json={"status": "resolved"},
    )

    # Move to information_sufficient (still not completed!)
    suff_patch = test_client.patch(
        f"/api/intentions/{intent_id}",
        json={"status": "information_sufficient"},
    )
    assert suff_patch.status_code == 200
    assert suff_patch.json()["status"] == "information_sufficient"

    # Confirm outcome with evidence
    confirm_res = test_client.post(
        f"/api/intentions/{intent_id}/confirm-outcome",
        json={
            "confirmed_by_user": True,
            "completion_evidence": "All pytest and live Ollama tests passed.",
        },
    )
    assert confirm_res.status_code == 200
    assert confirm_res.json()["status"] == "completed_with_verified_evidence"
    assert confirm_res.json()["progress"] == 100.0


def test_demo_load_dashboard_and_graph(test_client):
    load_res = test_client.post("/api/demo/load")
    assert load_res.status_code == 200
    assert load_res.json()["contents_created"] == 6

    dash = test_client.get("/api/dashboard")
    assert dash.status_code == 200
    assert dash.json()["total_stored_content"] == 6
    assert dash.json()["demo_items_count"] == 6

    graph = test_client.get("/api/knowledge-graph")
    assert graph.status_code == 200
    assert graph.json()["stats"]["total_nodes"] > 5

    clear_res = test_client.post("/api/demo/clear")
    assert clear_res.status_code == 200
    assert clear_res.json()["deleted_contents"] == 6
