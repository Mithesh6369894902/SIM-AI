# Expected Behaviour vs Model-Generated Responses

- **Deterministic Guarantees (Not LLM-generated)**:
  - PII masking (`[PHONE]`, `[EMAIL]`, `[CREDENTIAL]`, `[FINANCIAL_DATA]`) is deterministic regex-based masking.
  - Safety assessment levels (`urgent_safety_concern`, `elevated_concern`, `potential_concern`, `no_clear_indicators_detected`, `insufficient_context`) and emergency guidance (e.g. `112` / `cybercrime.gov.in` / `1930`) are 100% deterministic.
  - Intention state transitions (`Intent DNA` / `Outcome Closure`) require explicit user confirmation or evidence.
- **Model-Generated Outputs (Ollama `qwen2.5:3b` or Gemini `gemini-3.1-flash-lite`)**:
  - Conversational summaries, follow-up phrasing, and Shield `Explain with SIM AI` wording are generated dynamically at runtime and validated against Pydantic schemas + safety rules. They are never hardcoded.
