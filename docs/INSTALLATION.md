# SIM AI — Installation & Getting Started

## 1. Prerequisites & Minimum Tested Hardware

- **Tested Hardware**: Windows 11, AMD Ryzen 5 5500U, 8 GB RAM (`7.33 GB` usable), CPU-only execution
- **Python**: `3.11+`
- **Node.js**: `18+` (tested with Node `24.18.0`) & `npm`
- **Ollama** (for local inference): Installed locally with `qwen2.5:3b` (`ollama pull qwen2.5:3b`)
- **Google Gemini API Key** *(optional)*: Only needed if you enable `SIM_CLOUD_ENABLED=true`

---

## 2. Quick Start on Windows (Recommended)

From the repository root:

```cmd
Setup_SIM_AI.cmd
Start_SIM_AI.cmd
```

- `Setup_SIM_AI.cmd` creates `backend\venv`, installs Python and frontend dependencies, builds `frontend\dist`, and prepares `backend\.env` from `backend\.env.example` if missing.
- `Start_SIM_AI.cmd` starts Ollama (if installed) and launches FastAPI on `http://127.0.0.1:8000` (serving both the API and built React frontend).
- `Stop_SIM_AI.cmd` cleanly stops the local SIM AI server process.

---

## 3. Manual Setup (Cross-Platform)

### Step 1 — Clone the Repository
```bash
git clone <your-repository-url>
cd SIM-AI
```

### Step 2 — Backend Setup
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Pull the local Ollama model:
```bash
ollama pull qwen2.5:3b
```

### Step 3 — Frontend Build
```bash
cd ../frontend
npm install
npm run build
```

### Step 4 — Run Locally
From `backend/` (with `venv` activated):
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000` in your browser.

For frontend hot-reload during development, run in a second terminal from `frontend/`:
```bash
npm run dev
```
and open `http://127.0.0.1:5173`.

---

## 4. Environment Configuration (`backend/.env`)

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `SIM_DEFAULT_PROVIDER` | `local` | Default Standard Mode provider (`local` or `cloud`) |
| `SIM_CLOUD_ENABLED` | `false` | Enables optional Google Gemini in Standard Mode |
| `GEMINI_API_KEY` | *(empty)* | Google Gemini API key (never committed or sent to frontend) |
| `GEMINI_MODEL` | `gemini-3.1-flash-lite` | Cloud model identifier |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Local Ollama model |
| `SHIELD_LOCAL_ONLY` | `true` | Forces SIM Shield explanations to remain local-only |
| `SHIELD_CLOUD_ENABLED` | `false` | Must stay `false` to block cloud calls from Shield |

---

## 5. Troubleshooting

- **"SIM Cloud is disabled on this server"**: Set `SIM_CLOUD_ENABLED=true` and a valid `GEMINI_API_KEY=` in `backend/.env`, then restart the backend server.
- **Ollama connection offline**: Ensure the Ollama desktop app or `ollama serve` is running on `http://localhost:11434` and `qwen2.5:3b` is pulled.
- **First-run embedding download**: `sentence-transformers` (`all-MiniLM-L6-v2`) downloads on first use when online; if offline, SIM AI falls back to local hashing-TFIDF retrieval and reports the active backend in `/api/health`.
