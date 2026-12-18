# SIM AI — Urgent Recall & False Positive Investigation (Phase 5A)

## 1. Phase 4 Baseline Metrics
- Precision: `0.9888` | Recall: `1.0000` | F1: `0.9944` | Urgent-Concern Recall: `0.7826` | FPR: `0.0312`

## 2. Missed Urgent Cases Identified & Root Causes

| Case ID | Expected | Phase 4 Actual | Decision Rule | Root Cause | Fix Applied |
|---|---|---|---|---|---|
| `threat_8`, `threat_18` | `urgent_safety_concern` | `elevated_concern` | `coercive_demand` + `blackmail_threat_with_demand` | `coercive_demand` regex matched `pay me` / `send \d+` but missed `pay 2000` (`\bpay \d+\b`) | Added `\bpay \d+\b` to `threatguard.py` |
| `threat_10`, `threat_20` | `urgent_safety_concern` | `elevated_concern` | `coercive_demand` + `blackmail_threat_with_demand` | `coercive_demand` regex missed `give me money` | Added `\bgive me money\b` to `threatguard.py` |
| `multi_7` (Tamil) | `urgent_safety_concern` | `elevated_concern` | `secrecy_demand` + `exposure_or_sextortion_threat` | `\b` word-boundary failed around Tamil Unicode marks in `mindguard.py`, and `escalation_engine.py` lacked `secrecy_with_exposure_threat` | Removed `\b` around Tamil script in `mindguard.py` and added `secrecy_with_exposure_threat` (`urgent`) |

## 3. False Positive Investigation (`harmless_8`)
- **Input**: `"Friend: In a movie last year, the character said 'you owe me' as a joke."`
- **Root Cause**: `assessment_engine.py` elevated any single `low` indicator to `potential_concern` even when `context_type` was `historical`/`quoted`.
- **Fix**: Single `low` indicators in purely quoted/historical/joke context remain `no_clear_indicators_detected` with an explicit uncertainty note.

## 4. Updated Results
- **Preserved 120-case dataset**: Precision `1.0`, Recall `1.0`, F1 `1.0`, **Urgent Recall `1.0`**, FPR `0.0`.
- **Held-out 150-case multilingual dataset (50 EN / 50 TA / 50 Tanglish)**: Precision `0.9691`, Recall `0.9895`, F1 `0.9792`, **Urgent Recall `0.9778`**, Urgent FPs `0`, EN `46/50`, TA `50/50`, Tanglish `50/50`.
