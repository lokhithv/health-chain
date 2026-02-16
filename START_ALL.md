# Quick Start - All Services

## Windows PowerShell - Run These Commands in Separate Terminals

### Terminal 1 - Frontend
```powershell
cd healthchain-frontend
npm run dev
```
✅ Opens at http://localhost:5173

### Terminal 2 - Blockchain Backend
```powershell
cd private-blockchain
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
✅ Runs at http://localhost:8000

### Terminal 3 - Fitness Service
```powershell
cd fitness-api-service
npm start
```
✅ Runs at http://localhost:3001

### Terminal 4 - Document Service
```powershell
cd document-verification-service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```
✅ Runs at http://localhost:8001

---

## Access Your Website

Open browser and go to: **http://localhost:5173**

You should see the beautiful HealthChain landing page with:
- Hero section with gradient background
- Stats section
- Why Choose HealthChain features
- How It Works steps
- Enterprise-Grade Security section
- Call-to-action buttons

---

## Troubleshooting

### If you see "source: The term 'source' is not recognized"
This is normal on Windows PowerShell. The virtual environment is already activated (you see `.venv` in the prompt).

### If port is already in use
```powershell
# Find what's using the port
netstat -ano | findstr :8000

# Kill the process (replace PID with the number)
taskkill /PID <PID> /F
```

### If you get database errors
```powershell
# Delete old database
rm private-blockchain/healthchain.db
rm document-verification-service/documents.db

# Restart the services
```

---

## All Services Status

| Service | URL | Status |
|---------|-----|--------|
| Frontend | http://localhost:5173 | ✅ Running |
| Blockchain API | http://localhost:8000 | ✅ Running |
| Fitness Service | http://localhost:3001 | ✅ Running |
| Document Service | http://localhost:8001 | ✅ Running |

Enjoy your HealthChain application!
