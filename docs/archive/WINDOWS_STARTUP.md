# Windows Startup & Demonstration Guide

## Starting SIM AI (`Start_SIM_AI.cmd`)
Double-click `Start_SIM_AI.cmd` (or run from cmd/PowerShell in the repository root):
1. Verifies `backend\venv\Scripts\python.exe` exists.
2. Checks `frontend\dist\index.html` (builds it automatically via `npm run build` if missing).
3. Checks local Ollama (`http://127.0.0.1:11434/api/tags`) and `qwen2.5:3b` availability without downloading models automatically.
4. Prevents duplicate instances if `127.0.0.1:8000` is already listening.
5. Starts `uvicorn app.main:app --host 127.0.0.1 --port 8000` (loopback-only) and opens `http://127.0.0.1:8000/`.

## Stopping SIM AI (`Stop_SIM_AI.cmd`)
Run `Stop_SIM_AI.cmd` to stop only the local process listening on `127.0.0.1:8000`.
