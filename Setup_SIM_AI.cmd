@echo off
setlocal
title SIM AI Setup — Local Environment Preparation

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"

echo ==================================================
echo   SIM AI — Environment Setup
echo   Social Media Intelligence Mechanisms
echo ==================================================

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python 3.11+ was not found on PATH.
    pause
    exit /b 1
)

where node >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Node.js was not found on PATH.
    pause
    exit /b 1
)

if not exist "%BACKEND_DIR%\venv\Scripts\python.exe" (
    echo [INFO] Creating Python virtual environment in backend\venv...
    python -m venv "%BACKEND_DIR%\venv"
    if errorlevel 1 (
        echo [ERROR] Failed to create backend\venv.
        pause
        exit /b 1
    )
)

echo [INFO] Installing backend Python dependencies...
"%BACKEND_DIR%\venv\Scripts\python.exe" -m pip install -r "%BACKEND_DIR%\requirements.txt"
if errorlevel 1 (
    echo [ERROR] Backend dependency installation failed.
    pause
    exit /b 1
)

if not exist "%BACKEND_DIR%\.env" (
    if exist "%BACKEND_DIR%\.env.example" (
        copy "%BACKEND_DIR%\.env.example" "%BACKEND_DIR%\.env" >nul
        echo [INFO] Created backend\.env from .env.example (local-first defaults).
    )
)

echo [INFO] Installing frontend dependencies and building production bundle...
pushd "%FRONTEND_DIR%"
call npm install
if errorlevel 1 (
    popd
    echo [ERROR] npm install failed.
    pause
    exit /b 1
)
call npm run build
if errorlevel 1 (
    popd
    echo [ERROR] Frontend production build failed.
    pause
    exit /b 1
)
popd

where ollama >nul 2>nul
if errorlevel 1 (
    echo [WARN] Ollama CLI not found. Install Ollama and run 'ollama pull qwen2.5:3b' for local LLM inference.
) else (
    echo [OK] Ollama detected. Verify 'qwen2.5:3b' is installed via 'ollama list'.
)

echo [DONE] Setup complete. Run Start_SIM_AI.cmd to launch SIM AI on http://127.0.0.1:8000/.
pause
