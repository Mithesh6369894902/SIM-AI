# Browser-Local SIM Shield Architecture (Phase 11I)

When SIM AI runs in **Cloud Mode** (`VITE_API_BASE_URL` set) or **Offline Mode** (`!navigator.onLine`), **SIM Shield** executes exclusively inside browser memory via [`browserShieldEngine.ts`](../frontend/src/features/shield/services/browserShieldEngine.ts) and [`localOcr.ts`](../frontend/src/features/shield/attachments/localOcr.ts).

## Guarantees in Cloud & Offline Modes

- **Zero Network Calls**: `/api/shield/*` is never called when `API_ORIGIN` is remote or offline.
- **On-Device Engines**: PII masking, MindGuard, ThreatGuard, PrivacyGuard, FraudGuard, WhatsApp export parsing, and `tesseract.js` OCR all run locally in the browser.
- **Canvas Metadata Stripping**: Image re-encoding uses HTML5 `<canvas>` in browser memory (`URL.createObjectURL` + `URL.revokeObjectURL`).
- **Deterministic Guidance**: Optional LLM explanation falls back to approved multi-language (`en`, `ta`, `tanglish`) deterministic guidance—never Gemini.
- **PDF Honesty**: Binary PDF extraction is disabled in Cloud Mode with a clear explanation rather than uploading private PDFs to a cloud server.
