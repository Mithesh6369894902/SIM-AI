from pathlib import Path
from app.main import app


ROOT_DIR = Path(__file__).resolve().parents[2]
SHIELD_DIR = ROOT_DIR / "frontend" / "src" / "features" / "shield"


def test_sim_ai_rebranding_metadata():
    assert app.title == "SIM AI"
    assert "Speak Freely. Stay Protected." in app.description


def test_shield_workspace_has_no_standard_persistence_imports():
    shield_files = list(SHIELD_DIR.rglob("*.ts")) + list(SHIELD_DIR.rglob("*.tsx"))
    assert len(shield_files) >= 6

    forbidden = (
        "api/client",
        "localStorage",
        "sessionStorage",
        "/api/chat",
        "/api/content",
        "/api/conversations",
        "/api/dashboard",
    )
    for fpath in shield_files:
        text = fpath.read_text(encoding="utf-8")
        for token in forbidden:
            assert token not in text, f"Forbidden token '{token}' found in {fpath}"


def test_shield_backend_disabled_until_phase3():
    state_file = SHIELD_DIR / "services" / "shieldState.ts"
    text = state_file.read_text(encoding="utf-8")
    assert "backendAvailable: false" in text
