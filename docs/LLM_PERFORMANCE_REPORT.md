# SIM AI — Shield LLM Performance Report (Phase 5J)

**Hardware**: Windows 11, AMD Ryzen 5 5500U (CPU-only), 16 GB RAM, Integrated Radeon Graphics  
**Model**: Ollama `qwen2.5:3b` (`keep_alive: 0`, `temperature: 0.1`, `num_ctx: 1024`, `num_predict: 300`, `format: "json"`)

## 1. Deterministic vs. Local LLM Latency (Measured Separately)
- **Deterministic Safety Analysis (`POST /api/shield/analyze`)**:
  - Engine processing: `0.165 ms` avg / `0.233 ms` P95 (120-case eval); `0.209 ms` avg / `0.357 ms` P95 (150-case held-out)
  - End-to-end HTTP request: `9.43 ms`
- **Local LLM Explanation (`POST /api/shield/explain`, `keep_alive=0`)**:
  - With `timeout=45s` (initial 5-run benchmark): `5 / 5` timed out at `45.38s – 45.83s` (`avg 45.51s`) due to cold model reload (`1.9 GB`) on every `keep_alive=0` call, triggering deterministic fallback cleanly.
  - With `timeout=110s` and `num_predict=300` (live `qwen2.5:3b` verification): **Succeeded (`used_llm: true`, `fallback_used: false`)** in **`48,434.97 ms` (48.43s)** at **`3.55 tokens/sec`**.

## 2. Impact of `keep_alive=0`
- `keep_alive=0` unloads `qwen2.5:3b` from RAM immediately after each Shield explanation, minimizing idle RAM footprint on 16 GB Windows 11 at the cost of ~48s cold-reload + generation latency per request.
- Deterministic safety assessment (`~9 ms`) always renders immediately before the user optionally clicks **Explain with SIM AI**.
