# SIM AI Installation Guide (Windows 11)

## Prerequisites
- Python 3.11+, Node.js 20+, Ollama (`ollama pull qwen2.5:3b`).
- Optional: Google Gemini API key (never commit `backend/.env`).

## Setup Steps
1. Run `Setup_SIM_AI.cmd` from the project root, or manually:
   - `python -m venv backend\venv`
   - `backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt`
   - `copy backend\.env.example backend\.env`
   - `cd frontend && npm install && npm run build`
2. **Local-Only Mode (Default)**: Leave `SIM_CLOUD_ENABLED=false` and `SIM_DEFAULT_PROVIDER=local` in `backend/.env`.
3. **Cloud-Enabled Mode (Optional)**: Set `GEMINI_API_KEY=<your_key>` and `SIM_CLOUD_ENABLED=true` in `backend/.env`.
4. Launch with `Start_SIM_AI.cmd` (`http://127.0.0.1:8000/`).
