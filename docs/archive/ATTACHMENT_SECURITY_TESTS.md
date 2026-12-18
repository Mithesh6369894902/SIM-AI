# SIM Shield Attachment Security Tests

## 1. Automated Backend Security & Isolation Tests (`backend/tests/test_shield_attachments.py`)

Executed via `backend\venv\Scripts\python.exe -m pytest -v`:
- `test_shield_pdf_extract_and_canary_isolation`: Verifies in-memory PDF text extraction returns `[Page 1]` content while ensuring synthetic canary strings (`CANARY_PDF_*`) never appear in SQLite conversations, saved content, or standard endpoints.
- `test_shield_attachment_rejects_invalid_and_corrupt_files`: Verifies invalid/corrupt PDF and image payloads are rejected with `400`/`422` and sanitized error messages.
- `test_shield_image_inspect_warns_metadata_and_strips_copy`: Verifies PNG text-chunk metadata triggers category-level warnings without leaking raw values, and `strip_metadata=true` returns a clean metadata-free PNG data URL.

## 2. Browser & Network Security Verification (Playwright Chromium)
- **Zero External Requests**: Verified `external_urls: []` across the entire attachment, OCR, PDF, WhatsApp, and analysis flow.
- **Zero Console Errors**: Verified `console_errors: []`.
- **CSRF & Origin Enforcement**: Verified `GET /api/shield/token` + `X-Shield` header on `POST /api/shield/extract-pdf`, `POST /api/shield/inspect-image`, and `POST /api/shield/analyze`, all returning `200 OK` with `no-store` cache headers.
- **Emergency Clear & Exit**: Verified `10_emergency_clearing.png` clears all attachment previews, extraction text, and assessment state immediately.
