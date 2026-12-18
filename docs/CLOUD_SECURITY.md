# SIM AI — Cloud Security & Cost Controls

## Cloud Security
- `APP_ENV=production` enforces `Secure` + `HttpOnly` session cookies and exact `FRONTEND_ORIGIN` CORS allowlisting.
- `SIM_REQUIRE_AUTH=true` rejects unauthenticated Standard Mode API requests (`401`).
- `SHIELD_CLOUD_ENABLED=false` + browser-local Shield (`browserShieldEngine.ts`) ensures sensitive Shield inputs never reach the cloud server.

## Cost Controls & Free-Tier Expectations
- **Vercel (Hobby)**: Free static/SPA hosting; subject to fair-use bandwidth limits.
- **Render (Free Web Service)**: Sleeps after 15 minutes of inactivity (~30–60s cold start); 512 MB RAM (served by `requirements-cloud.txt`).
- **Neon / Supabase (Free Tier)**: Free PostgreSQL storage with compute/connection limits (`DB_POOL_SIZE=5`).
- **Google Gemini API**: Free tier has RPM/RPD quotas and Google may use free-tier inputs per its terms; `DAILY_CLOUD_REQUEST_LIMIT=50` bounds per-user usage. Always-on 24/7 SLA requires paid hosting tiers.
