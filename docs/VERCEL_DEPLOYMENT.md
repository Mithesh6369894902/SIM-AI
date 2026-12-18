# SIM AI — Vercel Frontend Deployment

1. Import your GitHub repository in **Vercel Dashboard -> Add New Project**.
2. Keep Root Directory as `.` (uses root `vercel.json`) or set Root Directory to `frontend` (uses `frontend/vercel.json`).
3. Set Environment Variable:
   - `VITE_API_BASE_URL` = `https://your-sim-ai-backend.onrender.com` (no trailing slash).
4. Deploy and copy your Vercel HTTPS URL (`https://your-app.vercel.app`) into `FRONTEND_ORIGIN` on your backend host.
5. Never put `GEMINI_API_KEY` or `AUTH_SECRET_KEY` in `VITE_*` variables.
