# SIM AI — API Documentation

*Social Media Intelligence Mechanisms — Speak Freely. Stay Protected.*

Base URL: `http://127.0.0.1:8000/api` (interactive OpenAPI docs at `http://127.0.0.1:8000/docs`).

## Endpoints

### Health & Settings
- `GET /health` — Database status, Ollama connectivity, active model, and embedding backend.
- `GET /settings` — Retrieve persisted model & retrieval settings.
- `PUT /settings` — Update Ollama URL, model name, temperature, and top-k memory.

### Chat & Conversations
- `GET /conversations?q=` — List or search persisted conversations.
- `POST /conversations` — Create a new conversation.
- `GET /conversations/{id}` — Retrieve conversation with full message history.
- `PATCH /conversations/{id}` — Rename a conversation.
- `DELETE /conversations/{id}` — Delete a conversation and its messages.
- `POST /chat` — Synchronous grounded chat response.
- `POST /chat/stream` — Server-Sent Events (`text/event-stream`) streaming chat response.

### Semantic Episodic Memory
- `GET /content` — List saved content (filterable by `platform`, `intention_id`).
- `POST /content` — Save content, compute embeddings, and run Knowledge Delta + Information Debt.
- `POST /content/upload` — Upload `.txt`, `.md`, or `.pdf` (max 5 MB) into memory.
- `POST /content/search` — Semantic similarity search returning ranked hits and scores.
- `DELETE /content/{id}` — Delete saved content.

### Intent DNA & Outcome Closure
- `GET /intentions` — List intentions with requirements and sufficiency summary.
- `POST /intentions` — Create a new confirmed intention.
- `PATCH /intentions/{id}` — Update intention fields or validate status transitions.
- `POST /intentions/{id}/confirm-outcome` — Confirm outcome closure (`completed_with_user_confirmation` or `completed_with_verified_evidence`).
- `POST /intentions/{id}/requirements` — Add a requirement / information gap.
- `PATCH /intentions/{id}/requirements/{req_id}` — Mark requirement resolved/unresolved.
- `DELETE /intentions/{id}` — Delete intention.

### Analytics, Graph & Demo
- `GET /dashboard` — Real database metrics (no synthetic data).
- `GET /knowledge-graph` — NetworkX graph nodes, edges, and stats.
- `GET /capabilities` — List all 15 problem-solving capabilities.
- `POST /demo/load` — Load explicitly labelled `[DEMO]` dataset.
- `POST /demo/clear` — Remove `[DEMO]` records.
