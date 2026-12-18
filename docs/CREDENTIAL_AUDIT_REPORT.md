# SIM AI — Redacted Credential & Publication Audit Report

## 1. Working Tree Scan
- `backend/.env` and `.env.local` contain local runtime credentials (`GEMINI_API_KEY`, `VERCEL_OIDC_TOKEN`) and are **excluded** from `SIM-AI-GITHUB-READY` and ignored by `.gitignore`.
- `backend/.env.example` and `frontend/.env.example` contain **zero** secret values (verified empty `GEMINI_API_KEY=` and `VITE_API_BASE_URL=`).
- `frontend/public/ocr/tesseract-core-lstm.wasm.js` triggered one regex false positive inside minified Tesseract WASM JS code (no actual API credential).

## 2. Historical Git Audit (Original Development Repo)
- Earlier local commit `d2429ef` on `feat/sim-purple-premium-ui` contained a Gemini API key (`[REDACTED]`) in `backend/.env.example`.
- Commit `801f119` removed it from the tree, but Git history in the development repo retains `d2429ef`.
- **Remediation**: `SIM-AI-GITHUB-READY` was built **without** `.git/` or historical Git objects, so it has zero secret history. **Manual Action Required**: Rotate that historical Gemini API key in Google AI Studio before publishing.
