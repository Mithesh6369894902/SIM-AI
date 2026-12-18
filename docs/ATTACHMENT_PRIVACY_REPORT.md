# SIM Shield Attachment Privacy Report

## 1. Ephemeral Data Lifecycle
1. **Validation & Hashing**: Files are validated client-side (`attachmentValidator.ts`) using magic bytes, size limits (5 MB/file, 15 MB total, max 5 files), and SHA-256 duplicate detection in memory.
2. **Extraction**:
   - Images: OCR runs locally in a browser Web Worker (`cacheMethod: "none"`). Metadata inspection (`POST /api/shield/inspect-image`) reads bytes via `io.BytesIO` in memory without creating temporary files.
   - WhatsApp / TXT / MD: Parsed in browser memory; WhatsApp speaker names are anonymized to `Participant A`, `Participant B`, etc.
   - PDF: Extracted in backend RAM (`io.BytesIO`) without executing JavaScript or fetching external links.
3. **Review & Masking**: Extracted text is editable in `ShieldExtractionReview.tsx`, then sent through the Phase 3 PII masker before Phase 4 deterministic safety engines.
4. **LLM Isolation**: Ollama (`POST /api/shield/explain`) continues to receive **only** the Phase 5 strict category allowlist—never raw images, PDFs, or OCR text.

## 2. Metadata Privacy
- Image inspection reports only category-level warnings (e.g., GPS location tag present, device identifier present, capture timestamp present, software tag present) and never exposes raw GPS coordinates or device serial numbers.
- Users can optionally download a metadata-stripped copy (`strip_metadata=true`) without modifying their original local file.

## 3. Cleanup & Honest Limitations
- Clear & Exit, mode switching, expiry (120s), and unmount revoke all `blob:` URLs, terminate the OCR worker, and clear all attachment state.
- **Honest limitations**: SIM AI cannot erase files already saved on the user's OS filesystem, OS clipboard history, or browser download history if the user chooses to download a metadata-stripped copy.
