# Start HealthChain with Web3Modal - Complete Commands

## Prerequisites
- Node.js and npm installed
- Python 3.8+ installed
- Backend and frontend dependencies installed

## Quick Start (Copy & Paste)

### Terminal 1: Start Backend
```powershell
cd private-blockchain
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Terminal 2: Start Frontend
```powershell
cd healthchain-frontend
npm run dev
```

**Expected Output:**
```
  VITE v4.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

### Terminal 3: Open Browser
```
http://localhost:5173
```

## Step-by-Step

### Step 1: Open First Terminal
```powershell
# Navigate to blockchain directory
cd private-blockchain

# Start the backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Wait for:
```
INFO:     Application startup complete
```

### Step 2: Open Second Terminal
```powershell
# Navigate to frontend directory
cd healthchain-frontend

# Start the frontend
npm run dev
```

Wait for:
```
➜  Local:   http://localhost:5173/
```

### Step 3: Open Browser
1. Open http://localhost:5173
2. You should see HealthChain landing page
3. Click wallet button in navbar
4. Select wallet provider
5. Approve connection
6. Done! ✓

## Verify Everything Works

### Check Backend
```powershell
# In a new terminal
curl http://localhost:8000/api/v1/blockchain/state
```

Should return:
```json
{
  "status": "success",
  "data": {
    "policies": [],
    "claims": [],
    "fitness_data": [],
    "audit_logs": []
  }
}
```

### Check Frontend
Open http://localhost:5173 in browser
- Should see HealthChain landing page
- Wallet button should be visible in navbar
- No console errors

### Check Wallet Connection
1. Click wallet button
2. Select wallet provider
3. Approve connection
4. Should see wallet address in navbar
5. Check browser console (F12) for logs

## Troubleshooting

### Backend Won't Start
```powershell
# Check if port 8000 is in use
netstat -ano | findstr :8000

# If in use, kill the process
taskkill /PID <PID> /F

# Then try again
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Won't Start
```powershell
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
npm install

# Try again
npm run dev
```

### Wallet Button Not Showing
1. Check browser console (F12)
2. Look for errors
3. Verify Web3ModalProvider is in App.jsx
4. Hard refresh page (Ctrl+F5)

### Connection Fails
1. Verify backend is running
2. Check firewall isn't blocking port 8000
3. Try different wallet provider
4. Clear browser cache

## Full Service Startup Script

### PowerShell Script (START_ALL_SERVICES.ps1)
```powershell
# Start Backend
Write-Host "Starting Backend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "cd private-blockchain; python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

# Wait for backend to start
Start-Sleep -Seconds 3

# Start Frontend
Write-Host "Starting Frontend..." -ForegroundColor Green
Start-Process powershell -ArgumentList "cd healthchain-frontend; npm run dev"

# Wait for frontend to start
Start-Sleep -Seconds 3

# Open browser
Write-Host "Opening browser..." -ForegroundColor Green
Start-Process "http://localhost:5173"

Write-Host "All services started!" -ForegroundColor Green
Write-Host "Backend: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
```

## Manual Service Startup

### Option 1: Three Separate Terminals

**Terminal 1:**
```powershell
cd private-blockchain
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2:**
```powershell
cd healthchain-frontend
npm run dev
```

**Terminal 3:**
```powershell
# Just open browser to http://localhost:5173
```

### Option 2: Using PowerShell Tabs

```powershell
# Open new tab and run backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Open new tab and run frontend
npm run dev

# Open browser to http://localhost:5173
```

## Service Ports

| Service | Port | URL |
|---------|------|-----|
| Frontend | 5173 | http://localhost:5173 |
| Backend | 8000 | http://localhost:8000 |
| Fitness API | 3001 | http://localhost:3001 |
| Doc Verification | 8001 | http://localhost:8001 |

## Environment Variables

### Frontend (.env)
```
VITE_BLOCKCHAIN_RPC_URL=http://localhost:8000
VITE_BLOCKCHAIN_CHAIN_ID=10
VITE_BLOCKCHAIN_NETWORK_NAME=HealthChain Private
VITE_API_BASE_URL=http://localhost:8000
VITE_FITNESS_API_URL=http://localhost:3001
```

### Backend (.env)
```
DATABASE_URL=sqlite:///./healthchain.db
API_HOST=0.0.0.0
API_PORT=8000
BLOCKCHAIN_CHAIN_ID=10
```

## Useful Commands

### Check if Services are Running
```powershell
# Check backend
curl http://localhost:8000/api/v1/blockchain/state

# Check frontend
curl http://localhost:5173
```

### Stop Services
```powershell
# Stop backend (Ctrl+C in terminal)
# Stop frontend (Ctrl+C in terminal)
```

### Restart Services
```powershell
# Kill all Python processes
taskkill /F /IM python.exe

# Kill all Node processes
taskkill /F /IM node.exe

# Then restart
```

### Clear Cache
```powershell
# Clear npm cache
npm cache clean --force

# Clear browser cache
# Ctrl+Shift+Delete in browser
```

## Testing Workflow

1. **Start Backend**
   ```powershell
   cd private-blockchain
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Start Frontend**
   ```powershell
   cd healthchain-frontend
   npm run dev
   ```

3. **Open Browser**
   - Go to http://localhost:5173

4. **Connect Wallet**
   - Click wallet button
   - Select wallet provider
   - Approve connection

5. **Test Features**
   - Navigate to Patient Dashboard
   - Submit a claim
   - View wellness points
   - Redeem discount

6. **Check Backend**
   - Open http://localhost:8000/api/v1/blockchain/state
   - Should see your data

## Common Issues & Fixes

### Port Already in Use
```powershell
# Find process using port
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F
```

### Module Not Found
```powershell
# Reinstall dependencies
npm install
pip install -r requirements.txt
```

### Connection Refused
```powershell
# Verify backend is running
curl http://localhost:8000

# If not, start it
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Wallet Not Connecting
1. Check browser console (F12)
2. Verify backend is running
3. Try different wallet provider
4. Clear browser cache

## Next Steps

1. ✓ Start backend
2. ✓ Start frontend
3. ✓ Open browser
4. ✓ Connect wallet
5. ✓ Test features
6. ✓ Check backend

## Support

If you encounter issues:
1. Check browser console (F12)
2. Check backend logs
3. Verify all services are running
4. Try restarting services
5. Clear cache and refresh

**Ready to start!**
