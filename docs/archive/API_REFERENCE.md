# SIM AI API Reference (`http://127.0.0.1:8000`)

- `GET /api/health` — Database, Ollama, and active embedding backend status.
- `POST /api/chat` & `POST /api/chat/stream` — Standard Mode sync/SSE chat (`provider`: `local` | `cloud`, `cloud_consent`: `bool`).
- `GET/POST/PATCH/DELETE /api/conversations` — Persistent conversation CRUD, pinning, and message editing.
- `GET/POST/PATCH/DELETE /api/content` & `POST /api/content/search` — Semantic memory CRUD & FAISS search.
- `GET/POST/PATCH/DELETE /api/intentions` — Intent DNA & Outcome Closure endpoints.
- `GET /api/dashboard`, `GET /api/knowledge-graph`, `GET /api/capabilities` — Analytics, NetworkX graph, and 15 capabilities.
- `GET/PUT /api/settings`, `GET /api/settings/providers`, `POST /api/settings/providers/test` — Settings & provider status/testing (never returns `GEMINI_API_KEY`).
- `GET /api/shield/status`, `GET /api/shield/token`, `POST /api/shield/analyze`, `POST /api/shield/explain`, `POST /api/shield/extract-pdf`, `POST /api/shield/inspect-image` — Ephemeral local-only Shield routes (`X-Shield` CSRF, `no-store` headers, cloud blocked `403`).
