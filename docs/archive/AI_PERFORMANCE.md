# SIM AI — AI & Safety Performance Summary (Phase 12D)

All measurements from verified runs (no fabricated benchmarks):
- **Browser-Local SIM Shield**: `0.035 ms` average across 150 synthetic cases.
- **Python Deterministic Safety Engines**: `0.186 ms` average (`0.274 ms` P95) across 120 synthetic cases.
- **Google Gemini (`gemini-3.1-flash-lite`)**: `1.54 s` total (`1.54 s` TTFT) on prior bounded smoke check.
- **Local Ollama (`qwen2.5:3b`, 8 GB RAM CPU-only)**: `26.72 s – 34.22 s` (`keep_alive=0`, Phase 6 Config C/D).
- **Offline Screenshot OCR (`tesseract.js`)**: `1.42 s` for 2 synthetic English images.
- **Context Bounding**: Cloud conversations cap prior cloud-approved history at 8 turns (<= 2,000 chars each) to control latency and token cost.
