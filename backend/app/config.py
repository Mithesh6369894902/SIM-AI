import os
import secrets
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _normalize_database_url(raw: str) -> str:
    url = (raw or "").strip()
    if not url:
        return f"sqlite:///{(DATA_DIR / 'intentra.db').as_posix()}"
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://") and "+" not in url.split("://", 1)[0]:
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


class Settings(BaseSettings):
    app_name: str = "SIM AI"
    app_version: str = "1.1.0"
    app_env: str = Field(default="development", alias="APP_ENV")
    runtime_mode: str = Field(default="local", alias="SIM_RUNTIME_MODE")
    host: str = "127.0.0.1"
    port: int = Field(default=8000, alias="PORT")
    database_url_raw: str = Field(default="", alias="DATABASE_URL")
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_enabled: bool | None = Field(default=None, alias="OLLAMA_ENABLED")
    default_model: str = "qwen2.5:3b"
    embedding_model: str = "all-MiniLM-L6-v2"
    max_upload_size_bytes: int = 5 * 1024 * 1024  # 5 MB
    ollama_timeout_seconds: float = 180.0
    allowed_extensions: tuple[str, ...] = (".txt", ".md", ".pdf")
    frontend_origin: str = Field(default="", alias="FRONTEND_ORIGIN")
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    auth_secret_key: str = Field(default="", alias="AUTH_SECRET_KEY")
    session_ttl_hours: int = Field(default=168, alias="SESSION_TTL_HOURS")
    require_auth: bool | None = Field(default=None, alias="SIM_REQUIRE_AUTH")
    google_client_id: str = Field(default="", alias="GOOGLE_CLIENT_ID")
    google_client_secret: str = Field(default="", alias="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = Field(default="", alias="GOOGLE_REDIRECT_URI")
    daily_cloud_request_limit: int = Field(default=50, alias="DAILY_CLOUD_REQUEST_LIMIT")
    db_pool_size: int = Field(default=5, alias="DB_POOL_SIZE")
    db_max_overflow: int = Field(default=5, alias="DB_MAX_OVERFLOW")

    model_config = {
        "env_prefix": "INTENTRA_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "populate_by_name": True,
    }

    @property
    def is_cloud_mode(self) -> bool:
        return self.runtime_mode.strip().lower() == "cloud"

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() == "production"

    @property
    def database_url(self) -> str:
        # Preserve INTENTRA_DATABASE_URL compatibility if set
        env_override = os.getenv("INTENTRA_DATABASE_URL", "").strip()
        return _normalize_database_url(self.database_url_raw or env_override)

    @property
    def effective_ollama_enabled(self) -> bool:
        if self.ollama_enabled is not None:
            return self.ollama_enabled
        return not self.is_cloud_mode

    @property
    def effective_require_auth(self) -> bool:
        if self.require_auth is not None:
            return self.require_auth
        return self.is_cloud_mode

    @property
    def effective_cors_origins(self) -> list[str]:
        origins = list(self.cors_origins)
        for extra in (self.frontend_origin or "").split(","):
            clean = extra.strip().rstrip("/")
            if clean and clean not in origins:
                origins.append(clean)
        return origins

    @property
    def effective_auth_secret(self) -> str:
        if self.auth_secret_key.strip():
            return self.auth_secret_key.strip()
        if self.is_cloud_mode and self.is_production:
            raise RuntimeError("AUTH_SECRET_KEY must be set in cloud production mode.")
        # Ephemeral dev secret generated once per process if not configured
        if not hasattr(self, "_ephemeral_secret"):
            object.__setattr__(self, "_ephemeral_secret", secrets.token_urlsafe(32))
        return getattr(self, "_ephemeral_secret")

    def validate_cloud_readiness(self) -> list[str]:
        errors: list[str] = []
        if self.is_cloud_mode and self.is_production:
            if not (self.database_url_raw.strip() or os.getenv("INTENTRA_DATABASE_URL", "").strip()):
                errors.append("DATABASE_URL is required in cloud production mode.")
            if not self.auth_secret_key.strip():
                errors.append("AUTH_SECRET_KEY is required in cloud production mode.")
            if not self.effective_require_auth:
                errors.append("SIM_REQUIRE_AUTH cannot be disabled in cloud production mode.")
        return errors


settings = Settings()
