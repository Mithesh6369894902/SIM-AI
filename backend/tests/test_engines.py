from app.capabilities import CAPABILITIES, detect_capability
from app.engines.info_debt import detect_information_debt_from_text
from app.engines.knowledge_delta import analyze_knowledge_delta


def test_all_15_capabilities_registered():
    assert len(CAPABILITIES) == 15
    numbers = [c.number for c in CAPABILITIES]
    assert numbers == list(range(1, 16))


def test_capability_auto_and_manual_routing():
    cap = detect_capability("Why did I bookmark this post? I forgot.")
    assert cap.id == "forgotten_saved_recovery"

    manual = detect_capability("random text", manual_capability_id="contradictory_advice_reasoning")
    assert manual.id == "contradictory_advice_reasoning"


def test_knowledge_delta_identifies_repeated_new_and_conflict():
    hist = [("SQLite Guide", "Always use SQLite for local-first single-node apps.")]
    incoming = "Never use SQLite! Always use microservices. Guaranteed 100% scalability."
    delta = analyze_knowledge_delta(incoming, hist)
    assert "sqlite" in delta.repeated_concepts
    assert "microservices" in delta.new_concepts
    assert len(delta.conflicting_info) >= 1
    assert len(delta.unsupported_assumptions) >= 1


def test_information_debt_detects_missing_steps_and_questions():
    text = "Step 1: Install Python. Step 3: Start uvicorn. Part 2 in bio! Why does CORS fail?"
    debts = detect_information_debt_from_text(text)
    categories = {cat for cat, _ in debts}
    assert "missing_step" in categories
    assert "unanswered_question" in categories
