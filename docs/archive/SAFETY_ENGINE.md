# SIM AI — Contextual Safety Engine (Phase 4)

*Speak Freely. Stay Protected.*

## 1. Architecture (`backend/app/engines/shield/`)
- `conversation_parser.py`: Unicode `NFKC` normalization, chronological line indexing, optional speaker label extraction (`Speaker: message`), quoted/historical/hypothetical context flags, and refusal detection.
- `context_engine.py`: Reuses Phase 3 `analyze_and_mask_text` to minimize PII before creating ephemeral `ParsedMessage` records.
- **Four Specialized Engines**:
  1. `mindguard.py`: Emotional coercion, guilt pressure, secrecy demands, isolation attempts, controlling monitoring.
  2. `threatguard.py`: Immediate physical danger, exposure/sextortion threats, coercive demands, repeated harassment.
  3. `privacyguard.py`: Cumulative privacy exposure across message positions (`phone`, `email`, `identifier`, `institution`, `location`, `address`, `credential`, `financial_data`, `person`).
  4. `fraudguard.py`: Advance-fee internship/job scams, OTP/credential harvesting, unrealistic earnings, artificial urgency/impersonation.
- `escalation_engine.py`: Temporal/contextual escalation (`pressure_after_refusal`, `blackmail_threat_with_demand`, `secrecy_with_control_or_isolation`).
- `evidence_engine.py`: Deduplicates overlapping indicators and aggregates message indexes.
- `assessment_engine.py`: Deterministic qualitative assessment (`insufficient_context`, `no_clear_indicators_detected`, `potential_concern`, `elevated_concern`, `urgent_safety_concern`).
- `safety_guidance.py`: Reviewed offline guidance templates (last reviewed `2026-12-17`).
