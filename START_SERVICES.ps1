# HealthChain - Start All Services
Write-Host "Starting HealthChain Services..." -ForegroundColor Cyan

# Start Private Blockchain (Port 8000)
Write-Host "[1/4] Starting Private Blockchain..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd private-blockchain; python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
Start-Sleep -Seconds 3

# Start Document Verification (Port 8002)
Write-Host "[2/4] Starting Document Verification..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd document-verification-service; python -m uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload"
Start-Sleep -Seconds 3

# Start Fitness API (Port 3001)
Write-Host "[3/4] Starting Fitness API..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd fitness-api-service; npm start"
Start-Sleep -Seconds 3

# Start Frontend (Port 5173)
Write-Host "[4/4] Starting Frontend..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd healthchain-frontend; npm run dev"
Start-Sleep -Seconds 2

Write-Host ""
Write-Host "All services started!" -ForegroundColor Green
Write-Host ""
Write-Host "URLs:" -ForegroundColor Cyan
Write-Host "  Backend:     http://localhost:8000" -ForegroundColor White
Write-Host "  Doc Verify:  http://localhost:8002" -ForegroundColor White
Write-Host "  Fitness API: http://localhost:3001" -ForegroundColor White
Write-Host "  Frontend:    http://localhost:5173" -ForegroundColor White
Write-Host ""
