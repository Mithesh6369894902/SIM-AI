# SIM AI — Vercel Deployment Guide

This guide explains how to deploy **SIM AI** (`Social Media Intelligence Mechanisms`) to **Vercel** as an official website.

## Architecture Overview

SIM AI consists of two parts:
1. **Frontend (`frontend/`)**: React + TypeScript + Vite + Tailwind CSS + locally bundled Tesseract.js OCR (`frontend/public/ocr/`).
   - Deployed directly on **Vercel** using the root [`vercel.json`](./vercel.json).
2. **Backend (`backend/`)**: Python FastAPI + SQLAlchemy + SQLite + FAISS + `sentence-transformers` (`all-MiniLM-L6-v2`) + Google Gemini + optional local Ollama (`qwen2.5:3b`).
   - **Important**: Vercel Python Serverless Functions have a 250 MB unzipped bundle limit and an ephemeral filesystem, which cannot package `torch` + `sentence-transformers` + `faiss-cpu` or persist SQLite/FAISS indexes. Host the FastAPI backend on a persistent Python host (e.g., Render, Railway, Fly.io, or Google Cloud Run) and connect it to your Vercel frontend via `VITE_API_BASE_URL`.

---

## Step 1 — Deploy the Backend (Persistent Python Host)

1. Deploy `backend/` to your Python host with start command:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
2. Set the backend environment variables (replace with your actual domains):
   ```env
   SIM_CLOUD_ENABLED=true
   SIM_DEFAULT_PROVIDER=cloud
   GEMINI_API_KEY=<your-gemini-api-key>
   GEMINI_MODEL=gemini-3.1-flash-lite
   INTENTRA_CORS_ORIGINS=["https://your-app.vercel.app"]
   SHIELD_EXTRA_HOSTS=your-backend-host.example.com
   SHIELD_EXTRA_ORIGINS=https://your-app.vercel.app
   SHIELD_LOCAL_ONLY=true
   SHIELD_CLOUD_ENABLED=false
   ```
   > **Privacy Note**: SIM Shield never sends private messages or attachments to Gemini (`SHIELD_CLOUD_ENABLED=false`). On a cloud-hosted backend without local Ollama, Shield's deterministic safety engines (MindGuard, ThreatGuard, PrivacyGuard, FraudGuard) and PII masking continue to work immediately, while optional local LLM explanations fall back cleanly to deterministic guidance.

---

## Step 2 — Deploy the Frontend on Vercel

### Option A: Vercel Dashboard (GitHub / Git)
1. Push your repository to GitHub (ensure `.env` and `backend/data/` remain gitignored).
2. In **Vercel Dashboard** -> **Add New Project**, import the repository.
3. Keep the **Root Directory** as `.` (the root [`vercel.json`](./vercel.json) automatically runs `cd frontend && npm install && npm run build` and serves `frontend/dist`).
4. Under **Environment Variables**, add:
   - `VITE_API_BASE_URL` = `https://your-backend-host.example.com` (no trailing slash)
5. Click **Deploy**.

### Option B: Vercel CLI
```bash
npm i -g vercel
vercel login
vercel --prod
```
When prompted for environment variables in Vercel Dashboard, set `VITE_API_BASE_URL` and redeploy.

---

## Step 3 — Verify Deployment

1. Open your Vercel URL (`https://your-app.vercel.app`).
2. Confirm the UI loads with Royal Purple & Pearl White styling and zero console errors.
3. Check **Settings** -> **Provider Status** to confirm the backend `/api/health` and Gemini provider status respond cleanly.
4. Test **SIM Shield** -> confirm private text analysis and client-side Tesseract.js OCR (`/ocr/...`) work without errors.
