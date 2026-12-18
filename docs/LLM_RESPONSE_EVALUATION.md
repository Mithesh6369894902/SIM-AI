# SIM AI — LLM Response & Validation Evaluation

- **Canary Isolation (`test_explain_allowlist_strips_arbitrary_sentences`)**: Confirmed raw canary strings injected into `indicator_ids` are stripped by `ShieldAllowlistContext` and never appear in the Ollama HTTP request payload.
- **Malformed & Unsafe Output Rejection (`test_explain_rejects_malformed_and_unsafe_llm_output`)**: Confirmed non-JSON responses, `"100% safe"` claims, `"pay the blackmailer"`, and unapproved `https://` URLs are rejected and replaced with localized deterministic fallback guidance.
- **Offline Fallback (`test_explain_ollama_unavailable_falls_back_cleanly`)**: Confirmed `ConnectionError` returns `200 OK` with `fallback_used: true` and approved protective guidance.
- **Live `qwen2.5:3b` Truncation Discovery**: Initial `num_predict=160` caused `qwen2.5:3b` to truncate JSON mid-object (triggering deterministic fallback cleanly); increased `num_predict=300` and `timeout=110s` for complete JSON generation.
