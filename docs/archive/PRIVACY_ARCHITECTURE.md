# SIM AI — Privacy Architecture (Phase 3)

*Speak Freely. Stay Protected.*

## 1. Data Flow & Trust Boundaries

```
[Browser Shield Workspace]
  - Isolated React Tree (frontend/src/features/shield/)
  - Ephemeral React state only (zero localStorage/sessionStorage/IndexedDB/URL params)
  - AbortController + generation counter + 120s absolute-timestamp expiry
        │
        │  POST /api/shield/analyze
        │  Headers: Content-Type: application/json, X-Shield: <CSRF token>
        ▼
[FastAPI Shield Router] (/api/shield/*)
  - Loopback Host validation + explicit Origin allowlist
  - Constant-time X-Shield CSRF validation (300s TTL)
  - Sliding-window rate limit (40 req / 60s) & 32 KB payload cap
  - asyncio.Semaphore(4) concurrency bound & 10s timeout
  - Security headers: Cache-Control: no-store, Referrer-Policy: no-referrer, CSP
        │
        ▼
[Local Privacy Engine] (shield_privacy.py)
  - Deterministic regex & context masking -> [PHONE], [EMAIL], [CREDENTIAL], [FINANCIAL_DATA], etc.
  - try/finally cleanup of raw input & intermediate line buffers
  - ZERO SQLite writes, ZERO FAISS indexing, ZERO logs, ZERO outbound HTTP
```

## 2. PII Detection & Masking Capabilities
Detects and masks:
- Credentials (`[CREDENTIAL]`): OTPs, PINs, passwords, verification codes, `sk-`/`ghp_` tokens
- Emails (`[EMAIL]`) & Phone numbers (`[PHONE]`)
- Financial / Govt IDs (`[FINANCIAL_DATA]`): 12-digit Aadhaar-like, PAN-like, UPI IDs, bank account/IFSC references
- Institutional IDs (`[IDENTIFIER]`): Student/Employee/Roll numbers
- Sensitive URLs (`[SENSITIVE_URL]`): URLs with token/auth/email/phone query params
- Addresses (`[ADDRESS]`), Locations (`[LOCATION]`), Institutions (`[INSTITUTION]`), Self-introduced names (`[PERSON]`)

## 3. Honest Limitations
- Deterministic pattern matching can miss context-dependent names or slang and may produce false positives (e.g., 10-digit non-phone numbers).
- Clearing removes application-managed references only; it cannot guarantee physical RAM erasure, OS swap clearing, clipboard history removal, browser extension isolation, or deletion of original files on disk.
- This prototype has not undergone an independent third-party security audit.
