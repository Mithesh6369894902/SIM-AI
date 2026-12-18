# SIM AI — Shield API Documentation (Phase 3)

Base prefix: `/api/shield` (isolated from `/api/chat`, `/api/content`, `/api/dashboard`).

## Security Headers Applied to All Shield Responses
- `Cache-Control: no-store, no-cache, must-revalidate, max-age=0`
- `Pragma: no-cache`
- `Referrer-Policy: no-referrer`
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `Permissions-Policy: camera=(), microphone=(), geolocation=()`
- `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'`

## Endpoints

### `GET /api/shield/status`
Returns Shield availability, persistence flag (`persistence_disabled: true`), `explain_available: false` (Phase 5), `max_input_chars: 20000`, `token_ttl_seconds: 300`, `result_ttl_seconds: 120`.

### `GET /api/shield/token`
Issues an ephemeral 32-byte cryptographically random `X-Shield` CSRF token valid for `300` seconds.

### `POST /api/shield/analyze`
- **Required Headers**: `Content-Type: application/json`, `Origin` (allowlisted loopback), `X-Shield: <token>`.
- **Body**: `{ "text": string (1..20000 chars), "include_masked_text": boolean }`
- **Response**: Line count, total redactions, category summaries (never raw PII), minimized text preview, processing latency (`ms`), limitations, and Phase 3 notice.
- **Error Responses**: Sanitized generic messages (`403`, `413`, `415`, `422`, `429`, `500`, `504`)—never echoing user input.

### `POST /api/shield/explain`
Explicitly returns HTTP `501 Not Implemented` until Phase 5 contextual LLM safety reasoning is implemented.
