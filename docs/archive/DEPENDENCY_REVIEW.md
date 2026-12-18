# Phase 9 Dependency & Software Quality Review

## 1. Python Environment (`backend/venv`)
Key verified packages:
- `fastapi==0.115.6`, `starlette==0.41.3`, `anyio==4.16.0`, `pydantic==2.10.4`, `SQLAlchemy==2.0.36`
- `httpx==0.28.1`, `pypdf==5.1.0`, `pillow==13.0.0`, `faiss-cpu==1.9.0.post1`, `sentence-transformers==3.3.1`, `torch==2.15.0+cpu`
- **Known warning**: `starlette==0.41.3` emits `DeprecationWarning: The anyio.abc.BlockingPortal alias is deprecated` when paired with `anyio==4.16.0`. No forced upgrade was applied to preserve verified stability.

## 2. Frontend Environment (`frontend/package.json`)
- Offline dependencies: `react`, `lucide-react`, `recharts`, `framer-motion`, `tesseract.js@7.0.0`, `@tesseract.js-data/eng`, `@tesseract.js-data/tam`.
- `npm audit --omit=dev` was blocked in the sandboxed environment (`403 Forbidden` to `registry.npmjs.org` by sandbox network policy) and was not uploaded to external scanning services.
