@echo off
setlocal enabledelayedexpansion
title SIM AI Launcher — Speak Freely. Stay Protected.

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"
set "VENV_PY=%BACKEND_DIR%\venv\Scripts\python.exe"

echo ==================================================
echo   SIM AI — Social Media Intelligence Mechanisms
echo   Local Loopback Launcher (127.0.0.1:8000)
echo ==================================================

if not exist "%VENV_PY%" (
    echo [ERROR] Python virtual environment not found at "%VENV_PY%".
    echo Please create backend\venv and install backend\requirements.txt first.
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\dist\index.html" (
    echo [INFO] Production frontend build not found. Building frontend\dist...
    where npm >nul 2>nul
    if errorlevel 1 (
        echo [ERROR] Node.js / npm is required to build frontend\dist.
        pause
        exit /b 1
    )
    pushd "%FRONTEND_DIR%"
    call npm run build
    if errorlevel 1 (
        popd
        echo [ERROR] Frontend build failed.
        pause
        exit /b 1
    )
    popd
)

"%VENV_PY%" -c "import httpx, sys; r=httpx.get('http://127.0.0.1:11434/api/tags', timeout=2.0, trust_env=False); models=[m.get('name','') for m in r.json().get('models',[])]; print('[OK] Ollama reachable. Models:', ', '.join(models) or 'none'); sys.exit(0 if any('qwen2.5:3b' in m for m in models) else 2)" 2>nul
if errorlevel 2 (
    echo [WARN] Ollama is running, but qwen2.5:3b was not listed. Standard/Shield deterministic modes still work; run 'ollama pull qwen2.5:3b' manually if needed.
) else if errorlevel 1 (
    echo [WARN] Local Ollama service is not reachable at http://127.0.0.1:11434.
    echo        SIM Shield deterministic safety analysis and offline OCR will still work; AI explanations will use deterministic fallback.
)

"%VENV_PY%" -c "import socket, sys; s=socket.socket(); ok=(s.connect_ex(('127.0.0.1', 8000))==0); s.close(); sys.exit(0 if ok else 1)"
if not errorlevel 1 (
    echo [INFO] SIM AI backend is already listening on http://127.0.0.1:8000. Opening browser...
    start "" "http://127.0.0.1:8000/"
    exit /b 0
)

echo [INFO] Starting SIM AI backend (bound strictly to 127.0.0.1:8000)...
start "SIM AI Server" /D "%BACKEND_DIR%" "%VENV_PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

echo [INFO] Waiting for http://127.0.0.1:8000/api/health ...
for /L %%i in (1,1,20) do (
    "%VENV_PY%" -c "import httpx, sys; r=httpx.get('http://127.0.0.1:8000/api/health', timeout=1.5, trust_env=False); sys.exit(0 if r.status_code==200 else 1)" 2>nul
    if not errorlevel 1 (
        echo [OK] SIM AI is ready at http://127.0.0.1:8000/
        start "" "http://127.0.0.1:8000/"
        exit /b 0
    )
    timeout /t 1 /nobreak >nul
)

echo [ERROR] SIM AI did not respond on http://127.0.0.1:8000/api/health within 20 seconds.
pause
exit /b 1
