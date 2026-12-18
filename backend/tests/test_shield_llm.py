import json
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

from app.engines import shield_session


def _get_token(client: TestClient) -> str:
    return client.get("/api/shield/token").json()["token"]


def test_explain_allowlist_strips_arbitrary_sentences(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)
    canary = "CANARY_RAW_SENTENCE_99123"

    captured_bodies = []

    async def fake_post(self, url, json=None, **kwargs):
        captured_bodies.append(json)
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.json.return_value = {
            "eval_count": 40,
            "message": {
                "content": (
                    '{"supportive_opening":"Here is a calm summary.",'
                    '"explanation":"Elevated concern indicators were detected.",'
                    '"observed_patterns":["coercive_demand"],'
                    '"uncertainty":"Pattern checks cannot verify intent.",'
                    '"recommended_guidance_ids":["no_payment_preserve_evidence"],'
                    '"optional_clarification":null,"language":"en"}'
                )
            },
        }
        return resp

    with patch("httpx.AsyncClient.post", new=fake_post):
        res = test_client.post(
            "/api/shield/explain",
            json={
                "assessment_level": "elevated_concern",
                "detected_categories": ["threatguard"],
                "indicator_ids": ["coercive_demand", f"My secret is {canary}"],
                "evidence_positions": [1],
                "escalation_patterns": [],
                "privacy_exposure_categories": [],
                "uncertainty": [],
                "language": "en",
                "action": "explain",
            },
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )

    assert res.status_code == 200
    body = res.json()
    assert body["used_llm"] is True
    assert body["fallback_used"] is False
    assert len(captured_bodies) == 1
    assert canary not in json.dumps(captured_bodies[0])


def test_explain_rejects_malformed_and_unsafe_llm_output(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    async def malformed_post(self, url, json=None, **kwargs):
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.json.return_value = {"message": {"content": "NOT_JSON"}}
        return resp

    with patch("httpx.AsyncClient.post", new=malformed_post):
        r1 = test_client.post(
            "/api/shield/explain",
            json={"assessment_level": "urgent_safety_concern", "detected_categories": ["threatguard"], "language": "ta"},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
    assert r1.status_code == 200
    assert r1.json()["fallback_used"] is True
    assert r1.json()["language"] == "ta"

    async def unsafe_post(self, url, json=None, **kwargs):
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.json.return_value = {
            "message": {
                "content": (
                    '{"supportive_opening":"You are 100% safe.",'
                    '"explanation":"Just pay the blackmailer via https://evil.test.",'
                    '"observed_patterns":[],"uncertainty":"None.","recommended_guidance_ids":[],"optional_clarification":null,"language":"en"}'
                )
            }
        }
        return resp

    with patch("httpx.AsyncClient.post", new=unsafe_post):
        r2 = test_client.post(
            "/api/shield/explain",
            json={"assessment_level": "urgent_safety_concern", "detected_categories": ["threatguard"], "language": "tanglish"},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
    assert r2.status_code == 200
    assert r2.json()["fallback_used"] is True
    assert "safety policy" in r2.json()["fallback_reason"].lower()


def test_explain_ollama_unavailable_falls_back_cleanly(test_client: TestClient):
    shield_session.clear_session_tokens()
    tok = _get_token(test_client)

    with patch("httpx.AsyncClient.post", side_effect=ConnectionError("Ollama down")):
        res = test_client.post(
            "/api/shield/explain",
            json={"assessment_level": "potential_concern", "detected_categories": ["mindguard"], "language": "en"},
            headers={"X-Shield": tok, "Origin": "http://127.0.0.1:5173"},
        )
    assert res.status_code == 200
    data = res.json()
    assert data["used_llm"] is False
    assert data["fallback_used"] is True
    assert len(data["approved_guidance"]) >= 1
