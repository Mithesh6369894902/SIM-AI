"""Phase 8 deterministic reliability, resource scheduling, DB index migration, and privacy tests."""

import asyncio
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.database import engine, run_safe_migrations
from app.engines.llm_scheduler import LLM_INFERENCE_SEMAPHORE, acquire_llm_slot
from app.engines.shield.llm_context import ShieldAllowlistContext
from app.engines.shield.llm_explainer import generate_shield_explanation
from app.engines import shield_session


def test_llm_scheduler_enforces_single_slot_and_non_queuing_timeout():
    async def _exercise():
        async with acquire_llm_slot(acquire_timeout=0.5):
            assert LLM_INFERENCE_SEMAPHORE.locked()
            timed_out = False
            try:
                async with acquire_llm_slot(acquire_timeout=0.05):
                    pass
            except asyncio.TimeoutError:
                timed_out = True
            assert timed_out is True
        assert not LLM_INFERENCE_SEMAPHORE.locked()

    asyncio.run(_exercise())


def test_safe_migrations_create_sqlite_performance_indexes():
    run_safe_migrations()
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")
        ).fetchall()
    index_names = {r[0] for r in rows}
    assert {
        "idx_conversations_pinned_updated",
        "idx_messages_conv_created",
        "idx_saved_contents_created",
        "idx_intentions_status",
    }.issubset(index_names)


def test_shield_explain_falls_back_when_scheduler_busy_or_timeout():
    ctx = ShieldAllowlistContext(
        action="explain",
        assessment_level="urgent_safety_concern",
        detected_categories=["threatguard"],
        indicator_ids=["blackmail_threat_with_demand"],
        evidence_positions=[1],
        escalation_patterns=[],
        privacy_exposure_categories=[],
        uncertainty=[],
        language="en",
    )

    async def _exercise():
        with patch.object(
            httpx.AsyncClient,
            "post",
            side_effect=httpx.ReadTimeout("simulated timeout"),
        ):
            res = await generate_shield_explanation(ctx)
        assert res["fallback_used"] is True
        assert res["used_llm"] is False
        assert len(res["approved_guidance"]) >= 1

    asyncio.run(_exercise())


def test_health_reports_exact_embedding_backend(test_client: TestClient):
    res = test_client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert "embedding_backend" in body
    assert body["embedding_backend"].startswith(("hashing-tfidf-384", "sentence-transformers:"))


def test_repeated_shield_analyze_and_token_rotation_stay_isolated(test_client: TestClient):
    shield_session.clear_session_tokens()
    canary = "CANARY_LOOP_PHASE8_9912"
    for _ in range(20):
        tok = test_client.get("/api/shield/token").json()["token"]
        r = test_client.post(
            "/api/shield/analyze",
            json={"text": f"Sender: Pay 5000 or I leak {canary}", "include_masked_text": True},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
        assert r.status_code == 200
        assert "no-store" in (r.headers.get("cache-control") or "")

    # Confirm zero leakage into standard SQLite endpoints
    assert test_client.get("/api/conversations").json() == []
    assert test_client.get("/api/content").json() == []
