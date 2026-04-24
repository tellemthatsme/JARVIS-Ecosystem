@echo off
color 0A
title J.A.R.V.I.S. Control Terminal
echo ==================================================
echo Booting J.A.R.V.I.S. Ecosystem...
echo ==================================================

echo Checking Ollama...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] Ollama is already running.
) else (
    echo [INFO] Starting Ollama in background...
    start "" ollama serve
    timeout /t 3 /nobreak > NUL
)

echo Starting J.A.R.V.I.S. Core Loop...
python main.py

pause
