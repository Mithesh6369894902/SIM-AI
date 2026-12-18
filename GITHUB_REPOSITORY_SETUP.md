# GitHub Repository Setup & Publication Guide

Use this checklist to manually publish **SIM AI** to GitHub after reviewing all local changes.

---

## 1. Recommended Repository Metadata

- **Repository Name**: `SIM-AI`
- **About Description** *(213 / 350 characters)*:
  `Privacy-conscious conversational AI combining semantic memory, dynamic user-defined goals, hybrid Ollama/Gemini routing, and isolated local social media safety analysis.`
- **Recommended Topics** *(15 topics)*:
  `generative-ai`, `llm`, `social-media-intelligence`, `digital-safety`, `privacy-preserving-ai`, `rag`, `semantic-search`, `faiss`, `fastapi`, `react`, `typescript`, `ollama`, `gemini`, `ocr`, `chatbot`

---

## 2. Social Preview & Visual Assets

- **Social Preview Image**: `docs/assets/github-social-preview.png` (`1280 × 640 px`)
  - Upload manually under **Repository Settings -> General -> Social preview -> Edit -> Upload an image**.
- **Custom Repository Banner**: `docs/assets/github-banner.svg` (`1600 × 450 px`)
- **Logo Mark**: `docs/assets/sim-logo.svg`

---

## 3. Pre-Publication Checklist

- [ ] **Rotate Exposed Key**: Commit `d2429ef` previously included a Gemini API key in `backend/.env.example`. Although `backend/.env.example` is now sanitized (`GEMINI_API_KEY=`), **rotate that key in Google AI Studio** before making any repository public, or squash/clean history if desired.
- [ ] **Review `.gitignore` Exclusions**: Confirm `.env`, `.env.local`, `backend/data/`, `*.db`, `backend/venv/`, `frontend/node_modules/`, and `release/` remain untracked.
- [ ] **Choose a License**: No `LICENSE` file has been added automatically. Select and add your preferred license (e.g., via GitHub's *Add file -> Create new file -> LICENSE*) before publishing.
- [ ] **Visibility**: Decide between **Private** (recommended if preserving existing commit history without squashing) or **Public** (after rotating the earlier key / squashing to a clean initial commit).

---

## 4. Manual Git Commands for Publication

After reviewing your working tree:

```bash
# 1. Inspect status and verify no secrets or databases are tracked
git status
git check-ignore -v backend/.env backend/data/intentra.db .env.local

# 2. Stage and commit your reviewed changes
git add .
git commit -m "docs: prepare SIM AI repository, branding, and documentation for publication"

# 3. Connect your GitHub repository and push (replace <your-github-username>)
git remote add origin https://github.com/<your-github-username>/SIM-AI.git
git branch -M main
git push -u origin main
```
