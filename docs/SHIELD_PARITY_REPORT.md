# SIM Shield — Python vs. Browser-Local Parity Report (Phase 12G)

> **Disclaimer**: Evaluated on synthetic, non-identifying datasets (`eval_shield_heldout.py`). Synthetic metrics do not establish real-world clinical, legal, or security accuracy.

## 1. 150-Case Held-Out Multilingual Parity (`50 EN / 50 TA / 50 Tanglish`)

| Engine | Precision | Recall | F1-Score | Urgent Recall | Urgent FP |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Python Deterministic Engines** | `0.9691` | `0.9895` | `0.9792` | `0.9778` | `0` |
| **Browser-Local TypeScript (`browserShieldEngine.ts`)** | `0.9765` | `0.8737` | `0.9222` | `0.9778` | `6` |

- **Python vs. Browser Disagreement Rate**: Risk `12 / 150` (`8.0%`), Urgent `6 / 150` (`4.0%`).
- **Average Browser-Local Latency**: `0.035 ms` per input.

## 2. Deduplicated Distinct-Input Metrics (`68` Unique Texts)

Because `eval_shield_heldout.py` repeats 10 Tamil and 10 Tanglish templates 5× each, distinct-text metrics are reported separately:

| Engine | Cases | Precision | Recall | F1-Score | Urgent Recall |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Python Deterministic Engines** | `68` | `0.9333` | `0.9767` | `0.9545` | `0.9412` |
| **Browser-Local TypeScript** | `68` | `0.9459` | `0.8140` | `0.8750` | `0.9412` |
