# SIM AI — Phase 11A Cloud Migration & Cross-Platform Audit

This audit documents every local-environment assumption in the pre-Phase-11 SIM AI codebase and defines the target dual-runtime architecture (`local` vs `cloud`).

## 1. Identified Local Dependencies & Failure Points

| Area | Current Implementation | Why It Fails When Laptop Is Off / In Cloud | Phase 11 Resolution |
| :--- | :--- | :--- | :--- |
| **Database Engine** | `backend/app/database.py` hardcodes `connect_args={"check_same_thread": False}`, SQLite `PRAGMA` event hooks, and `PRAGMA table_info(...)` migrations. | Raises driver errors on PostgreSQL (`psycopg`); SQLite file `backend/data/intentra.db` is ephemeral on Render/Railway. | Support both SQLite (`local`) and PostgreSQL (`cloud` via `DATABASE_URL` + pool sizing + dialect-aware migrations). |
| **Multi-User Isolation** | `backend/app/models.py` has no `User`, `UserSession`, or `owner_id` / `user_id` foreign keys. | Any visitor to a public URL would share one global conversation/goal/memory store. | Add `User`, `UserSession`, `UsageQuota`, and `user_id` ownership enforced at every backend query. |
| **Local LLM (Ollama)** | `ollama_base_url = "http://localhost:11434"`, `SIM_DEFAULT_PROVIDER = "local"`. | Cloud server `localhost:11434` has no Ollama; user's laptop Ollama is unreachable from the browser over HTTPS. | Cloud mode sets `OLLAMA_ENABLED=false`, defaults to **SIM Cloud (Gemini)** with consent, and displays *"Local AI is available in the desktop/local setup."* |
| **Embeddings & Memory** | `backend/requirements.txt` bundles `sentence-transformers`, `torch`, and `faiss-cpu`, checking `~/.cache/huggingface/hub`. | Exceeds 512 MB RAM / slug limits on affordable cloud Python hosts. | Split `backend/requirements-cloud.txt` (no `torch`/`faiss`); use lightweight per-user PostgreSQL/SQLite vector/lexical retrieval in cloud mode. |
| **SIM Shield Backend** | `frontend/src/features/shield/` posts to `/api/shield/analyze`, `/extract-pdf`, `/inspect-image`. | Hosting Shield on a cloud FastAPI server would send private messages/attachments off the user's device. | Port deterministic PII masking, MindGuard, ThreatGuard, PrivacyGuard, FraudGuard, PDF text extraction, and Canvas EXIF stripping into **browser-local** modules for Cloud Mode. |
| **CORS, Hosts & HTTPS** | `backend/app/config.py` defaults to `127.0.0.1:5173` / `localhost:5173`; `host="127.0.0.1"`. | Blocks Vercel HTTPS origins and cloud `PORT` binding. | Add `APP_ENV`, `SIM_RUNTIME_MODE`, `FRONTEND_ORIGIN`, `PORT` binding (`0.0.0.0` in cloud), and strict origin allowlisting. |
| **Mobile & Offline PWA** | No `manifest.webmanifest`, no Service Worker, no installable icons. | Cannot be installed as a mobile/desktop PWA or load the cached app shell offline. | Add PWA manifest, versioned static-only Service Worker (never caching API/auth/Shield data), and responsive mobile polish. |

## 2. Preserved Local-Mode Guarantees

- `Setup_SIM_AI.cmd`, `Start_SIM_AI.cmd`, and `Stop_SIM_AI.cmd` continue to run with `SIM_RUNTIME_MODE=local`, SQLite (`backend/data/intentra.db`), Ollama (`qwen2.5:3b`), and FAISS/MiniLM without requiring cloud accounts.
- Existing local SQLite data is preserved and never auto-uploaded to the cloud.
