# Phase 9 Security Review & Findings

> Note: This is an internal engineering defensive review using synthetic inputs. It does not constitute third-party security certification or penetration-test certification.

| Severity | Component | Description & Potential Impact | Applied Mitigation | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Medium** | `backend/app/main.py` (SPA & API responses) | Production frontend responses lacked a `Content-Security-Policy` header and static serving fallback. | Added CSP (`default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; ...`) on non-Shield routes, strict `default-src 'none'` on Shield routes, and path-confined SPA serving. | Mitigated & verified |
| **Medium** | `backend/app/engines/shield/llm_context.py` | `detected_categories` and `privacy_exposure_categories` accepted generic snake_case strings rather than strict enums. | Restricted both fields to explicit `Literal[...]` enumerations validated by Pydantic. | Mitigated & verified |
| **Low** | `documentExtractor.ts` / `ShieldExtractionReview.tsx` | Initial image inspection eagerly requested `strip_metadata=true`, holding a base64 cleaned copy in memory even if unrequested. | Changed initial inspection to `strip_metadata=false`; stripping now runs only on user click. | Mitigated & verified |
| **Low** | `localOcr.ts` / `documentExtractor.ts` | Tamil/mixed screenshot OCR can misread dark-mode Tamil glyphs. | Switched Tamil preprocessing to `grayscale(100%)` and added mandatory accuracy warning + editable review. | Mitigated; OCR limitation remains |
| **Informational** | `starlette/testclient.py:40` | External `DeprecationWarning` for `anyio.abc.BlockingPortal`. | Documented upstream origin without suppressing warnings globally. | Open upstream |
