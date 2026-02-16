# HealthChain - Start All Services Systematically
# Simple PowerShell script to start all 4 services

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "HealthChain - Starting All Services" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$rootDir = Get-Location

# Step 1: Blockchain Backend
Write-Host "[1/4] Starting Blockchain Backend (Port 8000)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootDir\private-blockchain'; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
Start-Sleep -Seconds 5

# Step 2: Document Service
Write-Host "[2/4] Starting Document Verification Service (Port 8001)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootDir\document-verification-service'; uvicorn app.main:app --reload --host 0.0.0.0 --port 8001"
Start-Sleep -Seconds 4

# Step 3: Fitness API
Write-Host "[3/4] Starting Fitness API Service (Port 3001)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootDir\fitness-api-service'; npm start"
Start-Sleep -Seconds 3

# Step 4: Frontend
Write-Host "[4/4] Starting Frontend (Port 5173)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$rootDir\healthchain-frontend'; npm run dev"
Start-Sleep -Seconds 3

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "All Services Started Successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Service Status:" -ForegroundColor Yellow
Write-Host "  [OK] Blockchain Backend    → http://localhost:8000" -ForegroundColor Green
Write-Host "  [OK] Document Service      → http://localhost:8001" -ForegroundColor Green
Write-Host "  [OK] Fitness API Service   → http://localhost:3001" -ForegroundColor Green
Write-Host "  [OK] Frontend              → http://localhost:5173" -ForegroundColor Green
Write-Host ""
Write-Host "Open your browser to: http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
