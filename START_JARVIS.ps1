Write-Host "==================================================" -ForegroundColor Green
Write-Host "Booting J.A.R.V.I.S. Ecosystem..." -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

$ollama = Get-Process ollama -ErrorAction SilentlyContinue
if ($ollama) {
    Write-Host "[OK] Ollama is already running." -ForegroundColor Cyan
} else {
    Write-Host "[INFO] Starting Ollama..." -ForegroundColor Yellow
    Start-Process -NoNewWindow ollama "serve"
    Start-Sleep -Seconds 3
}

Write-Host "Starting J.A.R.V.I.S. Core Loop..." -ForegroundColor Cyan
python main.py
