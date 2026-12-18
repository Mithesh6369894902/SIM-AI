from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.engines.embeddings import embedding_engine
from app.engines.llm import check_ollama_status
from app.models import AppSetting
from app.schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    url_setting = db.query(AppSetting).filter(AppSetting.key == "ollama_base_url").first()
    model_setting = db.query(AppSetting).filter(AppSetting.key == "default_model").first()
    ollama_url = url_setting.value if url_setting else settings.ollama_base_url
    active_model = model_setting.value if model_setting else settings.default_model

    if settings.effective_ollama_enabled:
        ollama_ok, models = await check_ollama_status(ollama_url)
    else:
        ollama_ok, models = False, []

    db_type = "SQLite WAL" if settings.database_url.startswith("sqlite") else "PostgreSQL"

    return HealthResponse(
        status="ok" if db_ok else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        database_connected=db_ok,
        database_type=db_type,
        ollama_connected=ollama_ok,
        ollama_model=active_model,
        available_models=models,
        embedding_backend=embedding_engine.backend_name,
        runtime_mode=settings.runtime_mode,
        require_auth=settings.effective_require_auth,
    )


@router.get("/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """Strict readiness probe failing closed when cloud production requirements are missing."""
    errors = settings.validate_cloud_readiness()
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        errors.append(f"Database unreachable: {exc}")
    if errors:
        raise HTTPException(status_code=503, detail="; ".join(errors))
    return {"ready": True, "runtime_mode": settings.runtime_mode}
