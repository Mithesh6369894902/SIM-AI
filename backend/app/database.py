from sqlalchemy import create_engine, event, inspect
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings


def _build_engine():
    url = settings.database_url
    if url.startswith("sqlite"):
        eng = create_engine(
            url,
            connect_args={"check_same_thread": False},
            pool_pre_ping=True,
        )

        @event.listens_for(eng, "connect")
        def _set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA temp_store=MEMORY")
            cursor.close()

        return eng

    return create_engine(
        url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=True,
    )


engine = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def run_safe_migrations() -> None:
    """Idempotently add new columns and indexes on SQLite or PostgreSQL without losing user data."""
    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())
    is_sqlite = settings.database_url.startswith("sqlite")

    with engine.begin() as conn:
        if "users" in existing_tables:
            ucols = {c["name"] for c in inspector.get_columns("users")}
            if "email_verified" not in ucols:
                default_val = "0" if is_sqlite else "FALSE"
                conn.exec_driver_sql(
                    f"ALTER TABLE users ADD COLUMN email_verified BOOLEAN NOT NULL DEFAULT {default_val}"
                )
            if "email_verified_at" not in ucols:
                ts_type = "DATETIME" if is_sqlite else "TIMESTAMP WITH TIME ZONE"
                conn.exec_driver_sql(f"ALTER TABLE users ADD COLUMN email_verified_at {ts_type}")
            if "auth_provider" not in ucols:
                conn.exec_driver_sql(
                    "ALTER TABLE users ADD COLUMN auth_provider VARCHAR(32) NOT NULL DEFAULT 'password'"
                )
            if "google_sub" not in ucols:
                conn.exec_driver_sql("ALTER TABLE users ADD COLUMN google_sub VARCHAR(128)")
                conn.exec_driver_sql(
                    "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_google_sub ON users(google_sub)"
                )
            if not is_sqlite:
                # Allow Google OAuth users without local passwords on existing PostgreSQL tables
                conn.exec_driver_sql("ALTER TABLE users ALTER COLUMN password_hash DROP NOT NULL")

        if "conversations" in existing_tables:
            cols = {c["name"] for c in inspector.get_columns("conversations")}
            if "is_pinned" not in cols:
                default_val = "0" if is_sqlite else "FALSE"
                conn.exec_driver_sql(
                    f"ALTER TABLE conversations ADD COLUMN is_pinned BOOLEAN NOT NULL DEFAULT {default_val}"
                )
            if "user_id" not in cols:
                conn.exec_driver_sql("ALTER TABLE conversations ADD COLUMN user_id INTEGER")
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_conversations_pinned_updated ON conversations(is_pinned DESC, updated_at DESC)"
            )
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_conversations_user ON conversations(user_id)"
            )

        if "messages" in existing_tables:
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_messages_conv_created ON messages(conversation_id, created_at)"
            )

        if "saved_contents" in existing_tables:
            cols = {c["name"] for c in inspector.get_columns("saved_contents")}
            if "user_id" not in cols:
                conn.exec_driver_sql("ALTER TABLE saved_contents ADD COLUMN user_id INTEGER")
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_saved_contents_created ON saved_contents(created_at DESC)"
            )
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_saved_contents_user ON saved_contents(user_id)"
            )

        if "intentions" in existing_tables:
            cols = {c["name"] for c in inspector.get_columns("intentions")}
            if "user_id" not in cols:
                conn.exec_driver_sql("ALTER TABLE intentions ADD COLUMN user_id INTEGER")
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_intentions_status ON intentions(status)"
            )
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_intentions_user ON intentions(user_id)"
            )

        if "knowledge_deltas" in existing_tables:
            cols = {c["name"] for c in inspector.get_columns("knowledge_deltas")}
            if "user_id" not in cols:
                conn.exec_driver_sql("ALTER TABLE knowledge_deltas ADD COLUMN user_id INTEGER")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
