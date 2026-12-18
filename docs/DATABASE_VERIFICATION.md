# SIM AI — Database & PostgreSQL Verification (Phase 12F)

- **SQLite Mode**: Verified live across all 60 pytest tests, WAL mode, foreign keys, and idempotent `run_safe_migrations()`.
- **PostgreSQL Compatibility**:
  - `backend/app/database.py` supports `postgresql+psycopg://` with connection pooling (`DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `pool_pre_ping=True`).
  - `test_postgresql_ddl_compiles_for_all_tables` compiled `CREATE TABLE` DDL for all ORM tables (`users`, `user_sessions`, `auth_tokens`, `conversations`, `messages`, `intentions`, `requirements`, `saved_contents`, `knowledge_deltas`, `app_settings`) under SQLAlchemy's `postgresql` dialect.
  - `backend/alembic.ini` and `backend/migrations/env.py` configured for Alembic migrations.
  - Cloud fail-closed verified (`test_cloud_production_fails_closed_when_config_missing` -> `/api/ready` returns `503` if `DATABASE_URL` or `AUTH_SECRET_KEY` is missing).
- **Live PostgreSQL Server**: **NOT VERIFIED** locally (Docker Desktop daemon was not running on this machine).
