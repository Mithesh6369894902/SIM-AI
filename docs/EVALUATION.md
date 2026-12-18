# SIM AI — Evaluation & Verification Summary

> **Scope & Honesty Note**: Automated tests and safety benchmarks below use synthetic, non-identifying datasets (`backend/tests/`). Synthetic classification metrics do not represent real-world clinical, legal, or production accuracy.

## 1. Automated Regression Suite

- **Backend (`pytest`)**: `54 passed, 1 third-party DeprecationWarning` (`starlette.testclient` `anyio.abc.BlockingPortal`) in `24.52s–26.20s` (`backend/venv/Scripts/python.exe -m pytest -v -W default`).
  - Covers API CRUD, semantic paraphrase retrieval, dynamic user-defined goals & `general_chat` routing (`test_dynamic_goals.py`), hybrid Gemini/Ollama routing & consent isolation (`test_hybrid_providers.py`), Shield CSRF/Host/Origin/PII masking (`test_shield_privacy.py`), contextual safety engines (`test_shield_safety.py`), Shield LLM allowlist (`test_shield_llm.py`), PDF/image attachment isolation (`test_shield_attachments.py`), and scheduler/SQLite reliability (`test_phase8_reliability.py`).
- **Frontend Production Build (`tsc -b && vite build`)**: Passed cleanly in `15.27s`.
- **Browser Verification (Playwright Chromium)**: Verified at `1366×768` against live `uvicorn` (`127.0.0.1:8000`) with `0` console errors and `0` `5xx` responses after dynamic-goal updates.

## 2. Synthetic Safety Classification Metrics

Evaluated against deterministic **MindGuard**, **ThreatGuard**, **PrivacyGuard**, and **FraudGuard** engines:

| Dataset | Cases | Precision | Recall | F1-Score | Urgent Recall | Urgent FP |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Phase 4 Baseline Dev Set | 120 synthetic | `0.9888` | `1.0000` | `0.9944` | `0.7826` | — |
| Phase 5 Updated Dev Set | 120 synthetic | `1.0000` | `1.0000` | `1.0000` | `1.0000` | `0` |
| Held-Out Multilingual Set (50 EN / 50 TA / 50 Tanglish) | 150 synthetic | `0.9691` | `0.9895` | `0.9792` | `0.9778` | `0` |

- **Deterministic Safety Engine Latency**: `0.186 ms` average (`0.274 ms` P95) on the 120-case dev set.

## 3. Inference & OCR Benchmarks (Reference Hardware)

Measured on Windows 11, AMD Ryzen 5 5500U, 8 GB DDR4 RAM (`7.33 GB` Windows-visible), integrated Radeon graphics, CPU-only inference:

| Workload | Configuration | Measured Latency | Notes |
| :--- | :--- | :---: | :--- |
| **Google Gemini (`gemini-3.1-flash-lite`)** | Cloud SSE smoke check | `1.54 s` total (`1.54 s` TTFT) | Single bounded smoke test |
| **Local Ollama (`qwen2.5:3b`)** | Shield explanation (`keep_alive=0`, Phase 6 Config C/D) | `26.72 s – 34.22 s` | CPU-only; unloads model after request |
| **Offline Screenshot OCR (`tesseract.js`)** | 2 synthetic English images | `1.42 s` | Dark-mode Tamil OCR observed at `~53%` accuracy |

> **Hardware Constraint**: Local inference latency on CPU-only 8 GB RAM hardware makes deterministic safety results display immediately while optional local LLM explanations stream asynchronously.
