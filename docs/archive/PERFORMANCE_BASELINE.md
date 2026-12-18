# Phase 8 Performance Baseline & Measurements

## 1. Phase 6 / Phase 7 Baseline
- **Shield Explanation (Phase 6 Config A–D)**:
  - Config A: `50.906 s`
  - Config B: `48.516 s`
  - Config C: `29.338 s`
  - Config D: `26.716 s`
- **Two-image English OCR (Phase 7)**: `1.424 s` (`1423.7 ms`)
- **Deterministic Safety Analysis (Phase 6/7)**: `~0.209 ms`
- **Frontend Initial JS Bundle (Phase 7)**: `888.93 kB` (`254.05 kB` gzip) monolithic chunk.

## 2. Phase 8 Partial Profiling & Bounded Measurements
During Phase 8 profiling (`task-904`, canceled after 300s to respect strict time budgets), partial live Ollama measurements on `qwen2.5:3b` recorded:
- `B_short_schema_keepalive0` (`num_predict=140`): `58257.2 ms` (`load_ms=13456.9`, `prompt_ms=5555.2`, `eval_ms=37386.5`, `3.74 tok/s`, truncated mid-JSON).
- `C_minimal_concise_keepalive0` (`num_predict=120`): `46950.5 ms` (`load_ms=10008.6`, `prompt_ms=4157.8`, `eval_ms=31491.0`, `3.81 tok/s`, truncated mid-JSON).
- `D_threads6_keepalive0` (`num_predict=120, num_thread=6`): `55712.2 ms` (`load_ms=17183.8`, `prompt_ms=4343.1`, `eval_ms=33239.2`, `3.61 tok/s`, truncated mid-JSON).
- `E_warm_60s_threads6` (`keep_alive=60s, num_thread=6`): `24883.3 ms` (`load_ms=29.2`, `prompt_ms=287.8`, `eval_ms=24116.6`, `4.98 tok/s`).

## 3. Final Phase 8 Bounded Verification (`verify_phase8_bounded.py`)
- **Cold Dev Server + Backend Readiness**: `6314.7 ms`
- **Active Embedding Backend**: `hashing-tfidf-384+faiss`
- **Mixed `eng+tam` OCR (single image)**: `1598.8 ms`
- **Emergency Clear & Exit**: `87.1 ms` (target `< 300 ms`)
- **Single Bounded Shield Explanation (`num_predict=170, num_ctx=512, num_thread=6, keep_alive=0`)**: `34221.5 ms` (`used_llm=true`, `fallback_used=false`, valid JSON schema).
