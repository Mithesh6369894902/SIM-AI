# SIM AI — Multilingual Evaluation (English, Tamil & Tanglish)

Evaluated on the synthetic subset of `backend/tests/eval_shield_dataset.py` with Unicode `NFKC` normalization:

| Language | Total Cases | Correct | Notes |
|---|---|---|---|
| **English (`en`)** | 110 | 109 | 1 false positive (`harmless_8` movie quote) |
| **Tanglish (`tanglish`)** | 7 | 7 | Covers secrecy, proof-of-love coercion, leak threats, registration fee, OTP, physical threat, and benign chat |
| **Tamil (`tamil`)** | 3 | 3 | Required removing `\b` word-boundary anchors around Tamil Unicode combining characters |

## Limitations
- Support is limited to curated safety & scam patterns in English, Tamil, and Tanglish; it is **not** comprehensive multilingual coverage.
- Regional slang, spelling variations, and sarcasm outside covered phrases may fall back to `no_clear_indicators_detected` or `insufficient_context`.
