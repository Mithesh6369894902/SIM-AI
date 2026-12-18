# SIM AI — Render / Railway Backend Deployment

1. Create a Web Service pointing to `backend/Dockerfile` (or import `render.yaml` as a Render Blueprint).
2. `backend/Dockerfile` installs `backend/requirements-cloud.txt` (optimized without `torch` or `faiss-cpu`) and runs:
   ```sh
   uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'
   ```
3. Set environment variables:
   - `APP_ENV=production`
   - `SIM_RUNTIME_MODE=cloud`
   - `SIM_REQUIRE_AUTH=true`
   - `SIM_CLOUD_ENABLED=true`
   - `SIM_DEFAULT_PROVIDER=cloud`
   - `OLLAMA_ENABLED=false`
   - `DATABASE_URL=<your-postgresql-url>`
   - `FRONTEND_ORIGIN=https://your-app.vercel.app`
   - `GEMINI_API_KEY=<your-gemini-key>`
   - `AUTH_SECRET_KEY=<random-64-char-secret>`
4. Health check path: `/api/health`.
