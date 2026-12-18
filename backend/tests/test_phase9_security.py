"""Phase 9 defensive security, CSP, allowlist enumeration, and semantic retrieval tests."""

import json
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.engines.embeddings import embedding_engine
from app.engines.shield.llm_context import ShieldAllowlistContext


def test_security_headers_and_csp_on_standard_and_shield_routes(test_client: TestClient):
    r_health = test_client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.headers.get("x-content-type-options") == "nosniff"
    assert r_health.headers.get("referrer-policy") == "no-referrer"
    assert r_health.headers.get("x-frame-options") == "DENY"
    csp = r_health.headers.get("content-security-policy") or ""
    assert "worker-src 'self' blob:" in csp
    assert "'wasm-unsafe-eval'" in csp

    r_shield = test_client.get("/api/shield/status")
    assert r_shield.status_code == 200
    assert "default-src 'none'" in (r_shield.headers.get("content-security-policy") or "")
    assert "no-store" in (r_shield.headers.get("cache-control") or "")


def test_shield_allowlist_rejects_unenumerated_categories():
    with pytest.raises(ValidationError):
        ShieldAllowlistContext(
            assessment_level="potential_concern",
            detected_categories=["arbitrary_category"],  # type: ignore[list-item]
        )
    with pytest.raises(ValidationError):
        ShieldAllowlistContext(
            assessment_level="potential_concern",
            privacy_exposure_categories=["raw_secret_dump"],  # type: ignore[list-item]
        )


def test_semantic_paraphrase_retrieval_ranks_relevant_content_first():
    items = [
        (1, json.dumps(embedding_engine.embed_text("How to bake sourdough bread at home with starter"))),
        (2, json.dumps(embedding_engine.embed_text("Saved Python FastAPI tutorial on building a local chatbot"))),
    ]
    ranked = embedding_engine.search("lost bookmark about creating a chatbot in Python", items, top_k=2)
    assert len(ranked) == 2
    assert ranked[0][0] == 2
