# SIM Shield Private Attachment Architecture

## 1. Module Layout

### Frontend (`frontend/src/features/shield/attachments/`)
- `attachmentValidator.ts`: Enforces max 5 attachments, 5 MB per file, 15 MB combined size, 12 MP decoded image cap, magic-byte signature verification, UTF-8/null-byte check for text files, and SHA-256 duplicate detection.
- `localOcr.ts`: Offline `tesseract.js` Web Worker wrapper configured with `/ocr/worker.min.js`, `/ocr/` core path, `/ocr/` lang path, and `cacheMethod: "none"` (no IndexedDB writes). Applies bounded canvas preprocessing (max 1800px dimension, grayscale + contrast enhancement) and supports `terminateOcrWorker()` on abort/cleanup.
- `whatsappParser.ts`: Parses common WhatsApp `.txt` export date/time formats, skips system notices, marks omitted media, and maps speaker names to `Participant A`, `Participant B`, etc.
- `documentExtractor.ts`: Routes validated attachments to local text reading, WhatsApp parsing, local OCR, or `POST /api/shield/extract-pdf` / `POST /api/shield/inspect-image`.
- `attachmentCleanup.ts`: Revokes `blob:` object URLs, terminates OCR workers, and clears in-memory extraction state.
- `ShieldAttachmentPreview.tsx` & `ShieldExtractionReview.tsx`: Reorderable attachment list (`↑`/`↓`/remove), metadata warnings, optional stripped image copy download, and editable extraction review before safety analysis.

### Backend (`backend/app/`)
- `engines/shield/attachment_inspector.py`:
  - `extract_pdf_in_memory(raw_bytes)`: Uses `io.BytesIO` + `pypdf.PdfReader` with 5 MB, 20-page, and 20,000-character bounds; rejects encrypted PDFs; warns when no text layer is found.
  - `inspect_image_in_memory(raw_bytes, strip_metadata=False)`: Uses `io.BytesIO` + `PIL.Image` (12 MP cap) to report category-level metadata warnings (GPS, device info, capture timestamp, software tags) without returning raw coordinates/serials, and optionally returns a metadata-stripped PNG/JPEG data URL.
- `routers/shield.py`: Exposes `POST /api/shield/extract-pdf` and `POST /api/shield/inspect-image` with `Host`/`Origin` allowlist checks, rate limiting, `X-Shield` CSRF token validation, and `Cache-Control: no-store` headers.

## 2. Isolation Guarantees
- Zero imports from standard chat persistence, SQLite models, FAISS, or Knowledge Graph.
- Zero disk writes to `uploads/` or temporary directories during PDF or image inspection.
