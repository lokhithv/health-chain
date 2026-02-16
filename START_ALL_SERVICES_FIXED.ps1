# HealthChain - Start All Services Script
# This script starts all required services for the HealthChain application

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  HealthChain - Starting All Services  " -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Function to start a service in a new window
function Start-ServiceInNewWindow {
    param(
        [string]$Name,
        [string]$Command,
        [string]$WorkingDirectory
    )
    
    Write-Host "Starting $Name..." -ForegroundColor Yellow
    
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = "powershell.exe"
    $startInfo.Arguments = "-NoExit -Command `"cd '$WorkingDirectory'; Write-Host '=== $Name ===' -ForegroundColor Green; $Command`""
    $startInfo.WorkingDirectory = $WorkingDirectory
    $startInfo.UseShellExecute = $true
    $startInfo.CreateNoWindow = $false
    
    try {
        $process = [System.Diagnostics.Process]::Start($startInfo)
        Write-Host "✓ $Name started (PID: $($process.Id))" -ForegroundColor Green
        Start-Sleep -Seconds 2
        return $true
    }
    catch {
        Write-Host "✗ Failed to start $Name : $_" -ForegroundColor Red
        return $false
    }
}

# Get the script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# 1. Start Private Blockchain Backend (Port 8000)
Write-Host ""
Write-Host "[1/4] Private Blockchain Backend" -ForegroundColor Cyan
$backendDir = Join-Path $scriptDir "private-blockchain"
$backendStarted = Start-ServiceInNewWindow -Name "Private Blockchain" -Command "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload" -WorkingDirectory $backendDir

if (-not $backendStarted) {
    Write-Host "Failed to start Private Blockchain. Exiting..." -ForegroundColor Red
    exit 1
}

# 2. Start Document Verification Service (Port 8001)
Write-Host ""
Write-Host "[2/4] Document Verification Service" -ForegroundColor Cyan
$docVerifyDir = Join-Path $scriptDir "document-verification-service"
$docVerifyStarted = Start-ServiceInNewWindow -Name "Document Verification" -Command "python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload" -WorkingDirectory $docVerifyDir

if (-not $docVerifyStarted) {
    Write-Host "Failed to start Document Verification Service. Exiting..." -ForegroundColor Red
    exit 1
}

# 3. Start Fitness API Service (Port 3001)
Write-Host ""
Write-Host "[3/4] Fitness API Service" -ForegroundColor Cyan
$fitnessDir = Join-Path $scriptDir "fitness-api-service"
$fitnessStarted = Start-ServiceInNewWindow -Name "Fitness API" -Command "npm start" -WorkingDirectory $fitnessDir

if (-not $fitnessStarted) {
    Write-Host "Failed to start Fitness API Service. Exiting..." -ForegroundColor Red
    exit 1
}

# 4. Start Frontend (Port 5173)
Write-Host ""
Write-Host "[4/4] Frontend Application" -ForegroundColor Cyan
$frontendDir = Join-Path $scriptDir "healthchain-frontend"
$frontendStarted = Start-ServiceInNewWindow -Name "Frontend" -Command "npm run dev" -WorkingDirectory $frontendDir

if (-not $frontendStarted) {
    Write-Host "Failed to start Frontend. Exiting..." -ForegroundColor Red
    exit 1
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  All Services Started Successfully!   " -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Service URLs:" -ForegroundColor Yellow
Write-Host "  • Private Blockchain:        http://localhost:8000" -ForegroundColor White
Write-Host "  • Document Verification:     http://localhost:8001" -ForegroundColor White
Write-Host "  • Fitness API:               http://localhost:3001" -ForegroundColor White
Write-Host "  • Frontend:                  http://localhost:5173" -ForegroundColor White
Write-Host ""
Write-Host "API Documentation:" -ForegroundColor Yellow
Write-Host "  • Blockchain API Docs:       http://localhost:8000/docs" -ForegroundColor White
Write-Host "  • Document Verify Docs:      http://localhost:8001/docs" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to close this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
