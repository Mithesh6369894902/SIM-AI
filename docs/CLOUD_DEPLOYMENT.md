# SIM AI — End-to-End Cloud Deployment Guide

Follow these manual steps to deploy SIM AI as an always-available cross-platform web app & PWA:

1. **Create a GitHub Repository**: Push the sanitized project files manually (see [MANUAL_GITHUB_PUBLICATION.md](../MANUAL_GITHUB_PUBLICATION.md)).
2. **Create a PostgreSQL Database**: Provision a free-tier Neon or Supabase PostgreSQL database ([POSTGRESQL_SETUP.md](POSTGRESQL_SETUP.md)).
3. **Configure Gemini Credentials**: Obtain a Gemini API key in Google AI Studio ([GEMINI_CONFIGURATION.md](GEMINI_CONFIGURATION.md)).
4. **Deploy Backend on Render/Railway**: Use `backend/Dockerfile` + `render.yaml` ([RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md)).
5. **Deploy Frontend on Vercel**: Set `VITE_API_BASE_URL` to your Render backend URL ([VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md)).
6. **Configure `FRONTEND_ORIGIN`**: Set `FRONTEND_ORIGIN=https://your-app.vercel.app` in your Render backend environment so CORS and `HttpOnly` cookies work over HTTPS.
7. **Verify**: Register a test account, confirm Standard Mode Gemini streaming, and verify SIM Shield runs on-device without network requests.
8. **Rollback**: Use Vercel Dashboard -> *Deployments -> Promote* or Render -> *Manual Deploy / Rollback* to revert to a previous healthy build.
