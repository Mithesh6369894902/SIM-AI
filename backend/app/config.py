from pathlib import Path
from pydantic_settings import BaseSettings


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    app_name: str = "SIM AI"
    app_version: str = "1.0.0"
    host: str = "127.0.0.1"
    port: int = 8000
    database_url: str = f"sqlite:///{(DATA_DIR / 'intentra.db').as_posix()}"
    ollama_base_url: str = "http://localhost:11434"
    default_model: str = "qwen2.5:3b"
    embedding_model: str = "all-MiniLM-L6-v2"
    max_upload_size_bytes: int = 5 * 1024 * 1024  # 5 MB
    allowed_extensions: tuple[str, ...] = (".txt", ".md", ".pdf")
    ollama_timeout_seconds: float = 180.0
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]

    model_config = {
        "env_prefix": "INTENTRA_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()
