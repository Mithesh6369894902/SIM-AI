# SIM AI — Privacy & Security Architecture

SIM AI separates everyday conversational knowledge management (**SIM Intelligence**) from sensitive conversation and threat inspection (**SIM Shield**) at both the UI component tree and FastAPI router levels.

## 1. Dual-Mode Data Boundaries

| Aspect | SIM Intelligence (Standard Mode) | SIM Shield (Private Mode) |
| :--- | :--- | :--- |
| **Primary Storage** | Local SQLite (`backend/data/intentra.db`) + FAISS index | Ephemeral in-memory processing only |
| **Conversation History** | Persistent (user-controlled rename, pin, edit, delete) | Never written to SQLite, logs, or search indexes |
| **Attachments** | Saved locally when uploaded to Content Memory | Processed in RAM; no persistent upload directory |
| **Cloud AI (Gemini)** | Disabled by default (`SIM_CLOUD_ENABLED=false`); requires explicit per-session consent | **Strictly prohibited** (`SHIELD_CLOUD_ENABLED=false`, fail-closed server enforcement) |
| **Result Lifecycle** | Retained until deleted by user | Auto-expires in **120 seconds** + manual **Clear & Exit** |

## 2. Cloud Consent & Memory Isolation

When `SIM_CLOUD_ENABLED=true` is configured in `backend/.env` and the user selects **SIM Cloud (Gemini)**:

1. **Explicit Consent**: The frontend displays a consent prompt before sending messages to the cloud provider (`cloud_consent=true`).
2. **No Automatic History Migration**: Existing local conversations, saved content, Knowledge Graph nodes, and unrelated user goals are not automatically transmitted to Gemini.
3. **Shield Exclusion**: All `/api/shield/*` endpoints reject cloud providers server-side regardless of client payload or environment flags.

## 3. SIM Shield Privacy Pipeline

1. **Request Hardening (`backend/app/engines/shield_session.py`)**:
   - Loopback-only host and origin allowlist by default (`127.0.0.1` / `localhost`, extensible only via explicit `SHIELD_EXTRA_HOSTS` / `SHIELD_EXTRA_ORIGINS`).
   - Short-lived CSRF tokens (`X-Shield`, 300-second TTL, rotated per analysis).
   - Strict 32 KB JSON body limit, 10 MB multipart attachment cap, semaphore-bounded concurrency (`4` slots), and per-IP sliding-window rate limiting (`40` req / `60s`).
   - Response headers: `Cache-Control: no-store`, `Pragma: no-cache`, `Referrer-Policy: no-referrer`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`.

2. **Deterministic PII Masking (`backend/app/engines/shield_privacy.py`)**:
   - Detects and replaces sensitive spans with typed placeholders (`[PERSON]`, `[PHONE]`, `[EMAIL]`, `[ADDRESS]`, `[LOCATION]`, `[IDENTIFIER]`, `[CREDENTIAL]`, `[FINANCIAL_DATA]`, `[INSTITUTION]`) before safety summarization.

3. **Local LLM Allowlist (`backend/app/engines/shield/llm_context.py`)**:
   - When the user requests an optional local explanation (`POST /api/shield/explain`), Ollama (`qwen2.5:3b`) receives **only** enumerated indicator codes, assessment level, relative message positions, speaker roles, and privacy category labels.
   - Raw messages, OCR transcripts, attachments, and personal identifiers never enter the LLM prompt.

4. **Attachment & Offline OCR (`frontend/src/features/shield/attachments/`)**:
   - Screenshot OCR runs in-browser via locally bundled `tesseract.js` WebAssembly assets (`frontend/public/ocr/`) with zero external CDN requests.
   - PDF text extraction and image EXIF/metadata stripping run in memory (`io.BytesIO`) without writing temporary files.

## 4. Honest Limitations

Application-level cleanup (`Clear & Exit` and 120-second expiry) clears React state and temporary references, **but cannot guarantee erasure** from:

- Operating system virtual memory / swap or Python/V8 garbage collection timing
- System clipboard history if the user copied text manually
- Original files saved on the user's device
- Third-party browser extensions or OS accessibility/screen-capture tools

SIM AI provides heuristic and LLM-assisted digital safety indicators for user awareness—it is **not** a clinical, legal, or certified security authority.
