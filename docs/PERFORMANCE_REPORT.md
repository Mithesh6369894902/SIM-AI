# SIM AI — Performance Benchmark Report

**Hardware**: Windows 11, AMD Ryzen 5 5500U (CPU-only), 16 GB RAM  
**Model**: Ollama `qwen2.5:3b` (Q4_K_M, `num_ctx: 2048`, `num_predict: 260`)

## 1. Measured Latencies

| Metric | Measured Value | Notes |
|---|---|---|
| Time to First Token (TTFT, SSE stream) | **27.437 s** | Includes prompt eval on CPU |
| Total Stream Generation Time | **37.779 s** | 71 streamed chunks |
| Generation Throughput | **6.87 tokens/s** | Post-TTFT CPU token rate |
| Avg Semantic Memory Search (`/api/content/search`) | **13.98 ms** | Range: 6.71 ms – 33.97 ms (`hashing-tfidf-384+faiss`) |
| Health API (`GET /api/health`) | **584.72 ms** | Includes live Ollama `/api/tags` check |
| Dashboard API (`GET /api/dashboard`) | **83.13 ms** | Live SQLite aggregation |
| Knowledge Graph API (`GET /api/knowledge-graph`) | **24.01 ms** | NetworkX graph construction |
| 5-Turn Conversation Latencies | **34.43s, 30.01s, 31.28s, 30.92s, 28.84s** | Stable across turns (last 8 messages window) |

## 2. Optimizations Applied During Audit
1. **Skipped unnecessary `torch` import when HF model is uncached** (`embeddings.py`): Checking `~/.cache/huggingface/hub` before importing `sentence_transformers` saved ~300 MB RAM and ~15s cold-start latency, preventing `llama-server` `CPU_REPACK` OOM errors on 16 GB RAM.
2. **Tuned Ollama `num_ctx` (2048) & `num_predict` (260)** (`llm.py`): Prevented 32K KV-cache allocation on CPU RAM and bounded synchronous response time.
3. **Compacted Orchestrator Prompt** (`orchestrator.py`): Limited retrieved excerpts to top 4 (360 chars each) and compact JSON, keeping input prompt size predictable across multi-turn conversations.
