# SIM AI — Functional Audit Report

*Social Media Intelligence Mechanisms — Beyond Scrolling. Towards Meaningful Outcomes.*

## 1. Rebranding Verification (Task 1)
Rebranded user-visible strings, titles, system prompts, FastAPI metadata, favicon (`frontend/public/favicon.svg`), and documentation from `INTENTRA LLM` to **SIM AI** (*SIM: An Intent-Aware Large Language Model-Based Framework for Social Media Intelligence and Everyday Problem Resolution*), while preserving internal database paths (`intentra.db`) and existing user data.

## 2. Browser UI Verification Status (Task 2)
- **Status**: **BLOCKED (Environment)**
- **Observed Error**: Chrome DevTools MCP reported `Could not find DevToolsActivePort for chrome at C:\Users\MITHESH D\AppData\Local\Google\Chrome\User Data\DevToolsActivePort (ENOENT)`.
- **Impact**: Automated Chrome screenshots and live DOM console/network inspection across the 7 pages could not be captured in this session.
- **To Unblock**: Open Chrome, navigate to `chrome://inspect/#remote-debugging`, enable remote debugging, and re-run the browser QA step.
- **Build & API Verification**: TypeScript compilation and Vite production bundle (`tsc -b && vite build`) succeeded with 0 errors, and all backend endpoints backing the 7 pages were verified via live HTTP/SSE tests.

## 3. Chatbot Functions Audit (Task 3)
Tested against live FastAPI (`127.0.0.1:8000`) + Ollama (`qwen2.5:3b`):

| Function | Status | Verification Method |
|---|---|---|
| New conversation | **PASS** | `POST /api/conversations` |
| Sending messages | **PASS** | `POST /api/chat` & `POST /api/chat/stream` |
| Real-time token streaming | **PASS** | SSE `meta`, `token`, `done` events (fixed `DetachedInstanceError` in `chat_stream`) |
| Stop generation | **PASS** | Client stream abort after first token |
| Regenerate response | **PASS (UI/API)** | Re-submits last user prompt to `/api/chat/stream` (`ChatPage.tsx`) |
| Copy response | **PASS (Code)** | Clipboard copy button with confirmation state (`ChatPage.tsx`) |
| Markdown & code blocks | **PASS (Code)** | `react-markdown` + `remark-gfm` + code copy button (`MarkdownRenderer.tsx`) |
| Conversation search | **PASS** | `GET /api/conversations?q=Audit+Test` |
| Rename conversation | **PASS** | `PATCH /api/conversations/{id}` |
| Delete conversation | **PASS** | `DELETE /api/conversations/{id}` |
| Persistent conversation history | **PASS** | `GET /api/conversations/{id}` returned persisted messages |
| Dark and light theme | **PASS (Code)** | `ThemeContext.tsx` + `Sidebar.tsx` toggle |
| File upload (`.txt`, `.md`, `.pdf`) | **PASS** | `POST /api/content/upload` + security tests |
| Model connection status | **PASS** | `GET /api/health` (`ollama_connected: true`, `qwen2.5:3b`) |
| Error handling when Ollama unavailable | **PASS** | Returned HTTP `503` cleanly when Ollama URL unreachable |

## 4. Semantic Memory Verification (Task 4)
- **Active Embedding Backend**: `hashing-tfidf-384+faiss` (384-dimensional normalized feature-hashing vectors + `FAISS IndexFlatIP`).
- **Sentence Transformer Status**: `sentence-transformers/all-MiniLM-L6-v2` is **not** cached locally in `~/.cache/huggingface/hub` and could not be downloaded in offline mode. The application intentionally falls back to `hashing-tfidf-384+faiss` (feature hashing of unigrams & bigrams, NOT deep neural semantic embeddings).
- **Recommended Lightweight CPU Model**: `sentence-transformers/all-MiniLM-L6-v2` (~90 MB download, 384-d, ~15 ms/query on Ryzen 5 5500U CPU). To enable neural embeddings, run once with internet access:
  ```powershell
  .\backend\venv\Scripts\python.exe -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
  ```
- **Paraphrased Query Test Results** (against `[DEMO]` dataset):
  1. `"keeping a single-node database fast for local AI"` (33.97 ms) -> Top hit: ID `3` (`[DEMO] Why SQLite + Monolith is Ideal for Local-First AI Apps`, score `0.3037`, URL `https://example.com/demo/sqlite-monolith-guide`)
  2. `"skipped steps in deployment guide"` (8.12 ms) -> Top hit: ID `1` (`[DEMO] FastAPI Deployment Thread (Incomplete Steps 1 & 3)`, score `0.1115`, URL `https://example.com/demo/fastapi-thread-1`)
  3. `"teammate unclear feedback on demo"` (6.71 ms) -> Top hit: ID `6` (`[DEMO] Shared Link from Teammate: Ambiguous Review DM`, score `0.1642`, URL `null`)
  4. `"reusing TCP connections for async streaming"` (7.14 ms) -> Top hit: ID `5` (`[DEMO] Asyncio & HTTPX Client Lifespan Notes`, score `0.1515`, URL `https://example.com/demo/async-httpx-notes`)

## 5. Intent DNA & Outcome Closure Verification (Task 6)
Tested with intention `"Build a zero-cost AI chatbot using Python"` and 4 requirements (`Local LLM`, `Backend`, `Frontend`, `Successful application testing`):
- After resolving only `Local LLM` and `Backend`:
  - Status automatically updated to `information_insufficient`, progress `37.5%`.
  - Unresolved requirements preserved: `Frontend`, `Successful application testing`.
  - Premature `POST /api/intentions/{id}/confirm-outcome` rejected with HTTP `400`.
- Retrieved in a new conversation (`POST /api/chat` with `intention_id`): LLM accurately reported `information_insufficient` and the 2 remaining gaps (`Frontend`, `Successful application testing`).
- After resolving `Frontend` and `Successful application testing`:
  - Status updated to `information_sufficient`, progress `75.0%` (**not** auto-completed).
- After explicit `POST /api/intentions/{id}/confirm-outcome` with evidence:
  - Status transitioned to `completed_with_verified_evidence`, progress `100.0%`.
