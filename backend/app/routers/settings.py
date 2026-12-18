from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import AppSetting
from app.providers import get_provider_status, test_provider_connection
from app.schemas import ProviderTestRequest, SettingsPayload

router = APIRouter(prefix="/api/settings", tags=["settings"])


def _get_setting(db: Session, key: str, default: str) -> str:
    row = db.query(AppSetting).filter(AppSetting.key == key).first()
    return row.value if row else default


def _set_setting(db: Session, key: str, value: str) -> None:
    row = db.query(AppSetting).filter(AppSetting.key == key).first()
    if row:
        row.value = value
    else:
        db.add(AppSetting(key=key, value=value))


@router.get("", response_model=SettingsPayload)
def get_settings(db: Session = Depends(get_db)):
    return SettingsPayload(
        ollama_base_url=_get_setting(db, "ollama_base_url", settings.ollama_base_url),
        default_model=_get_setting(db, "default_model", settings.default_model),
        temperature=float(_get_setting(db, "temperature", "0.3")),
        top_k_memory=int(_get_setting(db, "top_k_memory", "5")),
        external_api_enabled=_get_setting(db, "external_api_enabled", "false") == "true",
    )


@router.put("", response_model=SettingsPayload)
def update_settings(payload: SettingsPayload, db: Session = Depends(get_db)):
    _set_setting(db, "ollama_base_url", payload.ollama_base_url.strip())
    _set_setting(db, "default_model", payload.default_model.strip())
    _set_setting(db, "temperature", str(payload.temperature))
    _set_setting(db, "top_k_memory", str(payload.top_k_memory))
    _set_setting(db, "external_api_enabled", "true" if payload.external_api_enabled else "false")
    db.commit()
    return payload


@router.get("/providers")
async def providers_status(db: Session = Depends(get_db)):
    url = _get_setting(db, "ollama_base_url", settings.ollama_base_url)
    return await get_provider_status(ollama_base_url=url)


@router.post("/providers/test")
async def providers_test(payload: ProviderTestRequest, db: Session = Depends(get_db)):
    url = _get_setting(db, "ollama_base_url", settings.ollama_base_url)
    return await test_provider_connection(payload.provider, ollama_base_url=url)
