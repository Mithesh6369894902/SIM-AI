# Phase 8 Multilingual OCR Evaluation

## 1. Offline Bundled Assets (`frontend/public/ocr/`)
- `eng.traineddata.gz` (English)
- `tam.traineddata.gz` (Tamil, from `@tesseract.js-data/tam` `4.0.0_best_int`)
- `worker.min.js` and `tesseract-core*.wasm*` (served locally; `cacheMethod: "none"`, zero CDN calls).
- `ShieldState` selects `eng+tam` when the user selects Tamil (`ta`) and `eng` otherwise, calling `terminateOcrWorker()` in a `finally` block after extraction.

## 2. Measured Accuracy & Latency
- **English Light Screenshot (Phase 7)**: CER `0.037`, WER `0.037` (`I` vs `|` glyph substitution).
- **Tanglish Dark Screenshot (Phase 7)**: CER `0.0`, WER `0.0`.
- **Mixed English + Tamil Dark Screenshot (Phase 8 `eng+tam`, `verify_phase8_bounded.py`)**:
  - Latency: `1598.8 ms` (under 2s target).
  - Extracted output: `"Sender. Pay5000 orl leak your phocs.\n‘Send. (CTTERTETT EEETET) (Send OTP 482910)"`
  - **Limitation**: English words and safety-critical numbers (`Pay5000`, `482910`) were extracted, while rendered Tamil glyphs (`யாருக்கும் சொல்லாதே`) were garbled by Tesseract's `eng+tam` LSTM on dark background. Editable transcription review (`ShieldExtractionReview.tsx`) remains mandatory before safety analysis, and SIM Shield never silently autocorrects uncertain text.
