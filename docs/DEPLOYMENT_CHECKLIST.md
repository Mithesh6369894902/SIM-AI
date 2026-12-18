# SIM AI — Final Deployment Checklist

- [ ] Provision Neon/Supabase PostgreSQL and set `DATABASE_URL`
- [ ] Set `APP_ENV=production`, `SIM_RUNTIME_MODE=cloud`, `SIM_REQUIRE_AUTH=true`
- [ ] Generate and set `AUTH_SECRET_KEY` (64+ chars) and `FRONTEND_ORIGIN=https://<vercel-domain>`
- [ ] Set `GEMINI_API_KEY`, `SIM_CLOUD_ENABLED=true`, `OLLAMA_ENABLED=false`
- [ ] Configure `EMAIL_PROVIDER=smtp` and `SMTP_*` credentials for verification/reset emails
- [ ] Set `VITE_API_BASE_URL=https://<backend-domain>` in Vercel (or configure same-origin `/api` proxy)
- [ ] Verify `/api/ready` returns `200`, register a user, test Gemini streaming, and verify SIM Shield makes zero network calls
