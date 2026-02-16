# Start all HealthChain services

Write-Host "Starting HealthChain Services..." -ForegroundColor Cyan

# Start Private Blockchain (Port 8000)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd private-blockchain; python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
Write-Host "Started Private Blockchain on port 8000" -ForegroundColor Green
Start-Sleep -Seconds 3

# Start Document Verification (Port 8001)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd document-verification-service; python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload"
Write-Host "Started Document Verification on port 8001" -ForegroundColor Green
Start-Sleep -Seconds 3

# Start Fitness API (Port 3001)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd fitness-api-service; npm start"
Write-Host "Started Fitness API on port 3001" -ForegroundColor Green
Start-Sleep -Seconds 3

# Start Frontend (Port 5173)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd healthchain-frontend; npm run dev"
Write-Host "Started Frontend on port 5173" -ForegroundColor Green

Write-Host ""
Write-Host "All services started!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Yellow
Write-Host "Blockchain API: http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "Document API: http://localhost:8001/docs" -ForegroundColor Yellow
