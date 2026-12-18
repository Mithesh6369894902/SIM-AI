"""Tests for dynamic, user-driven conversational intelligence and zero predefined goals."""

from app.capabilities import detect_capability
from app.database import get_db
from app.engines.orchestrator import CORE_SYSTEM_PROMPT, build_reasoning_context
from app.main import app
from app.models import Conversation, Intention


def test_zero_predefined_goals_on_fresh_install_and_demo_load(test_client):
    assert test_client.get("/api/intentions").json() == []
    load_res = test_client.post("/api/demo/load")
    assert load_res.status_code == 200
    assert load_res.json()["intentions_created"] == 0
    assert test_client.get("/api/intentions").json() == []


def test_greetings_and_open_ended_chat_route_to_general_chat():
    assert detect_capability("Hello!").id == "general_chat"
    assert detect_capability("Explain how photosynthesis works in simple terms.").id == "general_chat"
    assert detect_capability("Enna panra?").id == "general_chat"


def test_unrelated_goals_do_not_leak_into_ordinary_chat_and_no_auto_creation(test_client):
    # User explicitly creates an arbitrary non-developer goal
    create_res = test_client.post(
        "/api/intentions",
        json={"title": "Run a 5K in under 30 minutes", "goal": "Build stamina for a local 5K run."},
    )
    assert create_res.status_code == 200

    db_gen = app.dependency_overrides[get_db]()
    db_session = next(db_gen)
    try:
        conv = Conversation(title="Topic Test")
        db_session.add(conv)
        db_session.commit()
        db_session.refresh(conv)

        # Ordinary unrelated query must NOT inject the 5K goal or create any new goal
        ctx = build_reasoning_context(
            db=db_session,
            user_query="What is a good recipe for masala dosa?",
            conversation_id=conv.id,
        )
        assert ctx["capability"].id == "general_chat"
        assert ctx["intention_summaries"] == []
        assert "masala dosa" in ctx["llm_messages"][-1]["content"].lower()
        assert "Run a 5K" not in ctx["llm_messages"][0]["content"]
        assert CORE_SYSTEM_PROMPT in ctx["llm_messages"][0]["content"]
        assert db_session.query(Intention).count() == 1

        # Explicit goal reference DOES retrieve the user's goal
        ctx_goal = build_reasoning_context(
            db=db_session,
            user_query="How is my 5K goal going?",
            conversation_id=conv.id,
        )
        assert len(ctx_goal["intention_summaries"]) == 1
        assert ctx_goal["intention_summaries"][0]["title"] == "Run a 5K in under 30 minutes"
    finally:
        db_gen.close()
