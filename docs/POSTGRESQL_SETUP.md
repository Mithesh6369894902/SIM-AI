# SIM AI — PostgreSQL Setup (Neon / Supabase)

1. Create a new PostgreSQL project on **Neon** or **Supabase**.
2. Copy the connection string (`postgresql://user:password@host/dbname?sslmode=require`).
3. Set `DATABASE_URL` in your cloud backend environment. `backend/app/config.py` automatically normalizes `postgres://` and `postgresql://` to `postgresql+psycopg://`.
4. On startup, FastAPI runs `Base.metadata.create_all(bind=engine)` and `run_safe_migrations()` idempotently.
5. **Local SQLite Isolation**: Existing local `backend/data/intentra.db` records are never auto-uploaded. Use `GET /api/auth/export` locally if you ever want to inspect or migrate your own standard records manually (never Shield data or demo content).
