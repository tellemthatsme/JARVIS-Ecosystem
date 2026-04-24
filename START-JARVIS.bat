@echo off
REM ═══════════════════════════════════════════════
REM JARVIS System Startup Script
REM ═══════════════════════════════════════════════

echo.
echo ╔══════════════════════════════════════════════╗
echo ║  JARVIS Unified AI System - Startup          ║
echo ╚══════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

echo [INFO] Python found
echo.

REM Check dependencies
echo [INFO] Checking dependencies...
python -c "import psutil" >nul 2>&1
if errorlevel 1 (
    echo [WARN] psutil not installed. Installing...
    pip install psutil
)

python -c "import langchain" >nul 2>&1
if errorlevel 1 (
    echo [WARN] langchain not installed. Installing...
    pip install langchain langchain-openai
)

python -c "from duckduckgo_search import DDGS" >nul 2>&1
if errorlevel 1 (
    echo [WARN] duckduckgo_search not installed. Installing...
    pip install duckduckgo-search
)

echo.
echo [OK] Dependencies checked
echo.

REM Check API keys
set OPENROUTER_API_KEY=
for /f "tokens=1,2 delims==" %%a in ('findstr /R "^OPENROUTER_API_KEY=" "%USERPROFILE%\.env" 2^>nul') do set OPENROUTER_API_KEY=%%b

if "%OPENROUTER_API_KEY%"=="" (
    echo [WARN] OPENROUTER_API_KEY not set in .env file
    echo       Voice AI and agents will have limited functionality
    echo.
) else (
    echo [OK] OpenRouter API key found
    echo.
)

REM Start server
echo ═══════════════════════════════════════════════
echo Starting JARVIS Server on http://localhost:9000
echo ═══════════════════════════════════════════════
echo.

start "JARVIS Server" cmd /k "cd /d %~dp0 && python jarvis_server.py"

REM Wait for server to start
echo [INFO] Waiting for server to start...
timeout /t 3 /nobreak >nul

REM Open dashboard
echo [INFO] Opening dashboard...
start jarvis_dashboard.html

echo.
echo ═══════════════════════════════════════════════
echo JARVIS System Started Successfully!
echo ═══════════════════════════════════════════════
echo.
echo Server: http://localhost:9000
echo Dashboard: jarvis_dashboard.html
echo SSE Stream: http://localhost:9000/stream
echo Health Check: http://localhost:9000/health
echo.
echo Press any key to exit this window...
pause >nul
