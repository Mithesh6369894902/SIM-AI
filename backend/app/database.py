from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)


@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA synchronous=NORMAL")
    cursor.execute("PRAGMA temp_store=MEMORY")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def run_safe_migrations() -> None:
    """Idempotently add new columns and indexes to existing SQLite tables without losing user data."""
    with engine.begin() as conn:
        cols = [
            row[1]
            for row in conn.exec_driver_sql("PRAGMA table_info(conversations)").fetchall()
        ]
        if cols and "is_pinned" not in cols:
            conn.exec_driver_sql(
                "ALTER TABLE conversations ADD COLUMN is_pinned BOOLEAN NOT NULL DEFAULT 0"
            )
        if cols:
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_conversations_pinned_updated ON conversations(is_pinned DESC, updated_at DESC)"
            )
        msg_cols = conn.exec_driver_sql("PRAGMA table_info(messages)").fetchall()
        if msg_cols:
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_messages_conv_created ON messages(conversation_id, created_at)"
            )
        content_cols = conn.exec_driver_sql("PRAGMA table_info(saved_contents)").fetchall()
        if content_cols:
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_saved_contents_created ON saved_contents(created_at DESC)"
            )
        int_cols = conn.exec_driver_sql("PRAGMA table_info(intentions)").fetchall()
        if int_cols:
            conn.exec_driver_sql(
                "CREATE INDEX IF NOT EXISTS idx_intentions_status ON intentions(status)"
            )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
