# SIM AI — Environment Configuration Reference

## Backend (`backend/.env`)

| Variable | Default | Description |
| :--- | :--- | :--- |
| `APP_ENV` | `development` | `development` or `production` |
| `SIM_RUNTIME_MODE` | `local` | `local` (SQLite + Ollama) or `cloud` (PostgreSQL + Gemini) |
| `DATABASE_URL` | *(empty -> SQLite)* | PostgreSQL connection URL in cloud mode |
| `FRONTEND_ORIGIN` | *(empty)* | Allowed HTTPS frontend origin(s) for CORS |
| `AUTH_SECRET_KEY` | *(ephemeral in dev)* | Required 64+ char secret in cloud production |
| `SIM_REQUIRE_AUTH` | `false` (local) / `true` (cloud) | Enforces authenticated user isolation |
| `DAILY_CLOUD_REQUEST_LIMIT` | `50` | Daily per-user Gemini request cap |
| `GEMINI_API_KEY` | *(empty)* | Google Gemini API key (backend only) |
| `SIM_CLOUD_ENABLED` | `false` | Enables consented Gemini chat |
| `OLLAMA_ENABLED` | `true` (local) / `false` (cloud) | Controls local Ollama usage |
| `SHIELD_LOCAL_ONLY` | `true` | Forces SIM Shield to remain local/on-device |
| `SHIELD_CLOUD_ENABLED` | `false` | Must stay `false` |

## Frontend (`frontend/.env`)

- `VITE_API_BASE_URL`: Hosted FastAPI backend origin (leave empty for local same-origin/dev proxy). Never place secrets in `VITE_*` variables.
