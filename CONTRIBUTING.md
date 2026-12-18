# Contributing to SIM AI

Thank you for your interest in contributing to **SIM AI** (*Social Media Intelligence Mechanisms*).

## Development Setup

1. Follow [docs/INSTALLATION.md](docs/INSTALLATION.md) to set up `backend/venv` and `frontend/node_modules`.
2. Copy `backend/.env.example` to `backend/.env` (keep `SIM_CLOUD_ENABLED=false` for offline development).

## Coding & Architecture Standards

- **Mode Isolation**: Never import standard chat persistence, SQLite models, or FAISS memory services into `frontend/src/features/shield/` or `backend/app/routers/shield.py` / `backend/app/engines/shield/`.
- **Privacy First**: Never log raw user messages, attachments, or API keys. Never enable cloud providers for SIM Shield.
- **Dynamic Goals**: Do not add predefined, hardcoded, or automatically created user goals.
- **Synthetic Test Data Only**: All automated tests and evaluation fixtures must use fictional, non-identifying data.

## Verification Before Opening a Pull Request

```bash
# Backend regression suite
cd backend
venv\Scripts\python.exe -m pytest -v -W default

# Frontend typecheck & production build
cd ../frontend
npm run build
```

## Pull Request Process

1. Keep changes focused on a single feature or fix.
2. Update relevant documentation in `docs/` if behavior or configuration changes.
3. Ensure `.env`, `backend/data/`, and build artifacts are not staged.
