# SIM Shield Offline OCR Evaluation

## 1. Selected Technology & Rationale
- **Engine**: `tesseract.js@7.0.0` (WebAssembly + Web Worker) with `@tesseract.js-data/eng`.
- **Bundling**: Worker (`worker.min.js`), WASM cores (`tesseract-core*.wasm*`), and English traineddata (`eng.traineddata.gz`) are served locally from `frontend/public/ocr/`.
- **Why chosen**:
  1. Runs 100% inside the browser sandbox without uploading sensitive screenshots to external APIs or disk.
  2. Zero third-party CDN calls (`external_urls: []` verified in Playwright).
  3. `cacheMethod: "none"` prevents IndexedDB persistence of OCR artifacts.

## 2. Preprocessing Pipeline (`localOcr.ts`)
- Decodes image via `createImageBitmap` / `<canvas>`, bounds longest edge to 1800px, converts to grayscale with contrast stretch before passing to the worker.
- Allows `terminateOcrWorker()` on cancellation, mode switch, or Clear & Exit.

## 3. Measured Performance & Accuracy (Playwright Chromium, Offline)
Measured on synthetic social-media-style chat screenshots (`820x240`, 26px text):

| Test Case | Character Error Rate (CER) | Word Error Rate (WER) | Extracted Output |
| :--- | :---: | :---: | :--- |
| `light_26px` | `0.037` | `0.037` | `"Me: \| said no.\nSender: Pay 5000 or \| leak your photos."` |
| `dark_26px` | `0.0` | `0.0` | `"Sender: Yaar kittayum sollatha.\nSender: Send OTP 482910."` |

- **2-image sequential extraction time**: `1423.7 ms` total (including worker initialization).

## 4. Known Limitations
- Only English (`eng.traineddata.gz`) is bundled by default; Tamil script (`tam`) is not bundled to keep initial bundle size bounded, though Tanglish (Latin-script Tamil) is recognized accurately as shown in `dark_26px` (`CER 0.0`).
- Stylized fonts, low-resolution thumbnails, or `I` vs `|` glyphs (e.g. `| said no.` in `light_26px`) can introduce minor OCR substitutions, which is why `ShieldExtractionReview.tsx` always presents an editable transcription before analysis.
