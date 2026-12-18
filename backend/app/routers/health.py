from fastapi import APIRouter, Depends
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

    ollama_ok, models = await check_ollama_status(ollama_url)

    return HealthResponse(
        status="ok" if db_ok else "degraded",
        app_name=settings.app_name,
        version=settings.app_version,
        database_connected=db_ok,
        ollama_connected=ollama_ok,
        ollama_model=active_model,
        available_models=models,
        embedding_backend=embedding_engine.backend_name,
    )
