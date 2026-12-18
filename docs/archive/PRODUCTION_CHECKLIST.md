# SIM AI — Production Deployment Checklist

- [ ] Rotate any previously exposed API keys before making repo public
- [ ] Provision Neon/Supabase PostgreSQL and set `DATABASE_URL`
- [ ] Set `APP_ENV=production`, `SIM_RUNTIME_MODE=cloud`, `SIM_REQUIRE_AUTH=true`
- [ ] Set strong random `AUTH_SECRET_KEY` and `FRONTEND_ORIGIN=https://<vercel-domain>`
- [ ] Set `GEMINI_API_KEY` and `SIM_CLOUD_ENABLED=true`, `OLLAMA_ENABLED=false`
- [ ] Set `VITE_API_BASE_URL=https://<backend-domain>` in Vercel
- [ ] Disable Vercel Authentication if public access is intended
- [ ] Verify registration/login, cross-user isolation, Gemini streaming, PWA install, and zero network calls in SIM Shield
