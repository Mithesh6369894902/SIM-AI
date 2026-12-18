# SIM Shield — Privacy Boundaries

1. **Never Sent to Cloud**: Shield text, OCR transcripts, WhatsApp exports, screenshots, and assessment results are never transmitted to Gemini, PostgreSQL, cloud FastAPI, or external analytics.
2. **Never Persisted**: Shield state is excluded from `localStorage`, `sessionStorage`, `IndexedDB`, Service Worker caches, and Standard Mode conversation history.
3. **Session Controls**: Automatic **120-second** result expiry and immediate **Clear & Exit** reset.
4. **Physical Erasure Limitation**: Application-level clearing cannot guarantee erasure from OS virtual memory/swap, system clipboard history, or external browser extensions.
