# SIM AI — Cloud Architecture

SIM AI supports two independent runtime modes controlled by environment variables:

1. **Local Mode (`SIM_RUNTIME_MODE=local`)**: FastAPI + SQLite + Ollama (`qwen2.5:3b`) + FAISS/MiniLM + local loopback SIM Shield.
2. **Cloud Mode (`SIM_RUNTIME_MODE=cloud`)**: Vercel React PWA + Render/Railway FastAPI (`requirements-cloud.txt`) + Neon/Supabase PostgreSQL + Google Gemini (`gemini-3.1-flash-lite`) + multi-user PBKDF2/`HttpOnly` session auth + **100% browser-local SIM Shield**.

In Cloud Mode:
- Standard Mode chats, saved content, and user goals sync per authenticated `user_id` in PostgreSQL.
- Ollama is disabled on the cloud server (`OLLAMA_ENABLED=false`), and the UI clearly states *"Local AI is available in the desktop/local setup."*
- SIM Shield runs strictly in browser memory (`browserShieldEngine.ts` + `tesseract.js` WASM), making zero calls to the cloud backend or Gemini.
