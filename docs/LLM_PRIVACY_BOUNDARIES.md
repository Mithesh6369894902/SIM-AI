# SIM AI — Shield LLM Privacy Boundaries

## Strict Allowlist Context (`ShieldAllowlistContext`)
Only these sanitized fields are permitted in `POST /api/shield/explain` and forwarded to local Ollama:
- `assessment_level`, `detected_categories`, `indicator_ids` (strictly validated alphanumeric/`_`/`-` tokens), `evidence_positions`, `escalation_patterns`, `privacy_exposure_categories`, `uncertainty`, `language`, `action`.

## Explicitly Excluded
- Raw conversation text, masked conversation text, attachments, emails, phone numbers, locations, credentials, financial IDs, standard chat history, and arbitrary client prompts.
- **Trade-off Limitation**: Because the LLM never sees original phrasing, it cannot independently re-interpret nuanced wording or slang beyond the deterministic indicators.
