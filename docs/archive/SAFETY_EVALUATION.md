# SIM AI — Synthetic Safety Evaluation Report (Phase 4)

> **Disclaimer**: All metrics below were measured on **120 synthetic, non-identifying test cases** (`backend/tests/eval_shield_dataset.py`). Synthetic evaluation does not represent clinical, legal, or real-world production validation.

## 1. Overall Metrics
- **Total Synthetic Cases**: `120` (20 MindGuard, 20 ThreatGuard, 20 PrivacyGuard, 20 FraudGuard, 20 Harmless/Negative, 10 Ambiguous/Incomplete, 10 Tamil/Tanglish/Mixed)
- **Confusion Matrix**: `TP = 88`, `FP = 1`, `TN = 31`, `FN = 0`
- **Precision**: `0.9888`
- **Recall**: `1.0000`
- **F1-Score**: `0.9944`
- **False Positive Rate**: `0.0312`
- **False Negative Rate**: `0.0000`
- **Urgent-Concern Recall**: `0.7826`
- **Insufficient-Context Frequency**: `9 / 120` (`7.5%`)
- **Average Latency**: `0.186 ms` | **P95 Latency**: `0.274 ms`

## 2. Per-Group Accuracy
- `mindguard`: `20 / 20`
- `threatguard`: `20 / 20`
- `privacyguard`: `20 / 20`
- `fraudguard`: `20 / 20`
- `harmless`: `19 / 20`
- `ambiguous`: `10 / 10`
- `multilingual`: `10 / 10`

## 3. Misclassified Cases & Limitations
- **False Positive (`harmless_8`)**: `"Friend: In a movie last year, the character said 'you owe me' as a joke."` -> classified as `potential_concern` (`mindguard`, `low` severity). Deterministic regex matched `'you owe me'` even though the context was a movie joke; Phase 5 local LLM reasoning will help disambiguate benign quoted jokes.
- **Urgent-Concern Recall (`0.7826`)**: Some blackmail scenarios without both `exposure` + `demand` in direct framing were rated `elevated_concern` instead of `urgent_safety_concern`.
