# SIM AI — Shield Local LLM Architecture (Phase 5)

## 1. Hybrid Safety Authority
- **Authoritative Deterministic Layer** (`backend/app/engines/shield/`): Owns `assessment_level`, `detected_categories`, `indicators`, `evidence_positions`, `immediate_guidance`, and `recommended_actions`.
- **Conversational Explanation Layer** (`POST /api/shield/explain` -> `llm_explainer.py`): Uses local Ollama (`http://localhost:11434`, `qwen2.5:3b`, `keep_alive=0`, `temperature=0.1`, `num_ctx=1024`, `num_predict=300`, `format="json"`, `trust_env=False`).
- **Fail-Closed Validation & Fallback**: Every LLM JSON response is validated against `ShieldLLMExplanation` and `FORBIDDEN_LLM_PATTERNS`. Invalid JSON, unsafe phrasing, unapproved URLs, or Ollama unavailability triggers localized deterministic fallback guidance (`en`, `ta`, `tanglish`).
