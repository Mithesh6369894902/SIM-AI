# Phase 8 Resource Management & Frontend/DB Optimization

## 1. Bounded CPU Inference Scheduling
- `backend/app/engines/llm_scheduler.py` enforces `LLM_INFERENCE_SEMAPHORE = asyncio.Semaphore(1)` so concurrent Standard Chat and Shield requests cannot thrash CPU/RAM.
- Shield requests use `acquire_llm_slot(acquire_timeout=2.0)` so they fail fast to deterministic fallback instead of queuing sensitive context indefinitely.

## 2. Frontend Code Splitting (`frontend/src/App.tsx` & `localOcr.ts`)
| Asset / Chunk | Before (Phase 7) | After (Phase 8) |
| :--- | :---: | :---: |
| Initial Main JS (`index-*.js`) | `888.93 kB` (`254.05 kB` gzip) | `366.72 kB` (`112.94 kB` gzip) |
| `DashboardPage` (Recharts) | Bundled in main | `420.88 kB` (`113.86 kB` gzip, lazy) |
| `ShieldWorkspace` | Bundled in main | `50.75 kB` (`14.13 kB` gzip, lazy) |
| `tesseract.js` wrapper | Bundled in main | `15.83 kB` (`6.83 kB` gzip, dynamic import) |
| Secondary Pages (5 routes) | Bundled in main | `1.88 kB`–`11.93 kB` each (lazy) |

## 3. SQLite & Semantic Retrieval (`backend/app/database.py`)
- Enabled `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`, and `PRAGMA temp_store=MEMORY` for Standard Mode.
- Added idempotent `CREATE INDEX IF NOT EXISTS` migrations for `conversations(is_pinned DESC, updated_at DESC)`, `messages(conversation_id, created_at)`, `saved_contents(created_at DESC)`, and `intentions(status)`.
- `/api/health` accurately reports `embedding_backend: "hashing-tfidf-384+faiss"` when `all-MiniLM-L6-v2` is not present in the local HuggingFace cache.
