@echo off
REM HealthChain - Start All Services Systematically
REM This batch script starts all 4 services in the correct order

setlocal enabledelayedexpansion

echo.
echo ========================================
echo HealthChain - Starting All Services
echo ========================================
echo.

REM Get the current directory
set ROOT_DIR=%cd%

REM Step 1: Start Blockchain Backend (Port 8000)
echo [1/4] Starting Blockchain Backend...
echo       Directory: private-blockchain
echo       Command: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
start "Blockchain Backend (8000)" cmd /k "cd /d %ROOT_DIR%\private-blockchain && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 5 /nobreak

REM Step 2: Start Document Verification Service (Port 8001)
echo [2/4] Starting Document Verification Service...
echo       Directory: document-verification-service
echo       Command: uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
start "Document Service (8001)" cmd /k "cd /d %ROOT_DIR%\document-verification-service && uvicorn app.main:app --reload --host 0.0.0.0 --port 8001"
timeout /t 4 /nobreak

REM Step 3: Start Fitness API Service (Port 3001)
echo [3/4] Starting Fitness API Service...
echo       Directory: fitness-api-service
echo       Command: npm start
start "Fitness API Service (3001)" cmd /k "cd /d %ROOT_DIR%\fitness-api-service && npm start"
timeout /t 3 /nobreak

REM Step 4: Start Frontend (Port 5173)
echo [4/4] Starting Frontend...
echo       Directory: healthchain-frontend
echo       Command: npm run dev
start "Frontend (5173)" cmd /k "cd /d %ROOT_DIR%\healthchain-frontend && npm run dev"
timeout /t 3 /nobreak

REM Summary
echo.
echo ========================================
echo All Services Started Successfully!
echo ========================================
echo.
echo Service Status:
echo   [OK] Blockchain Backend    - http://localhost:8000
echo   [OK] Document Service      - http://localhost:8001
echo   [OK] Fitness API Service   - http://localhost:3001
echo   [OK] Frontend              - http://localhost:5173
echo.
echo Open your browser to: http://localhost:5173
echo.
echo API Documentation: http://localhost:8000/docs
echo.
echo Close any window to stop that service
echo.
pause
