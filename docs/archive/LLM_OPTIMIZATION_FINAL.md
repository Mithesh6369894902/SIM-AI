# Phase 8 Local LLM Optimization Report

## 1. Selected Production Configuration
- **Model**: `qwen2.5:3b` (3.1B Q4_K_M, local Ollama at `http://localhost:11434`, no cloud fallback).
- **Shield Mode (`backend/app/engines/shield/llm_explainer.py`)**:
  - `keep_alive: 0` (unloads model after Shield request to avoid retaining model state).
  - `num_ctx: 512`, `num_predict: 170`, `temperature: 0.1`, `num_thread: 6`, `format: "json"`.
  - Timeout: `60.0 s` with `acquire_llm_slot(acquire_timeout=2.0)` and immediate deterministic fallback.
- **Standard Mode (`backend/app/engines/llm.py`)**:
  - `num_ctx: 2048`, `num_predict: 260`, `num_thread: 6`, SSE streaming behind `LLM_INFERENCE_SEMAPHORE`.

## 2. Key Engineering Findings
- Setting `num_predict <= 140` caused `qwen2.5:3b` to truncate 7-field JSON objects mid-string (`valid_schema: false`). Raising `num_predict` to `170` with concise prompt rules (`<=18 words` per field) restored valid JSON output (`used_llm: true`, `34.22 s` including cold model load).
- On CPU-only Ryzen 5 5500U, cold model loading (`7.4 s`–`17.2 s` per `keep_alive=0` call) plus `~2.5`–`5.0 tok/s` generation prevents Shield explanations from consistently finishing under 15 seconds while `keep_alive=0` is enforced. **Privacy (`keep_alive=0`) is prioritized over warm-cache latency.**
- Standard Chat TTFT was not re-benchmarked in a standalone loop after canceling `task-904` to stay within the 3-minute live-inference budget.
