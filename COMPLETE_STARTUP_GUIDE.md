# HealthChain - Complete Startup Guide

## Quick Start (Automated)

### Option 1: PowerShell Script (Recommended for Windows)

```powershell
# Run from the root directory (D:\health-chain)
.\START_ALL_SERVICES.ps1
```

This will automatically:
1. Start Blockchain Backend (Port 8000)
2. Start Document Verification Service (Port 8001)
3. Start Fitness API Service (Port 3001)
4. Start Frontend (Port 5173)

Each service opens in its own window with proper initialization delays.

### Option 2: Batch Script

```cmd
# Run from the root directory (D:\health-chain)
START_ALL_SERVICES.bat
```

Same as PowerShell but using Windows batch commands.

---

## Manual Startup (Step by Step)

If you prefer to start services manually, follow this order:

### Step 1: Blockchain Backend (Port 8000) - START FIRST

Open **Terminal 1** and run:

```powershell
cd private-blockchain
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Wait for**: `INFO:     Application startup complete.`

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

---

### Step 2: Document Verification Service (Port 8001) - START SECOND

Open **Terminal 2** and run:

```powershell
cd document-verification-service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

**Wait for**: `INFO:     Application startup complete.`

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8001
INFO:     Application startup complete.
```

---

### Step 3: Fitness API Service (Port 3001) - START THIRD

Open **Terminal 3** and run:

```powershell
cd fitness-api-service
npm start
```

**Wait for**: `Server running on port 3001` or similar

Expected output:
```
> fitness-api-service@1.0.0 start
> node server.js
Server running on port 3001
```

---

### Step 4: Frontend (Port 5173) - START FOURTH

Open **Terminal 4** and run:

```powershell
cd healthchain-frontend
npm run dev
```

**Wait for**: `VITE ... ready in ... ms`

Expected output:
```
VITE v... ready in ... ms

➜  Local:   http://localhost:5173/
➜  press h to show help
```

---

## Verify All Services Are Running

Once all 4 services are started, verify they're working:

### Check Blockchain Backend
```powershell
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "HealthChain Private Blockchain",
  "version": "1.0.0"
}
```

### Check Document Service
```powershell
curl http://localhost:8001/health
```

### Check Fitness Service
```powershell
curl http://localhost:3001/health
```

### Check Frontend
Open browser: **http://localhost:5173**

---

## Service Startup Order & Dependencies

```
1. Blockchain Backend (8000)
   ↓ (waits 5 seconds)
2. Document Service (8001)
   ↓ (waits 4 seconds)
3. Fitness API Service (3001)
   ↓ (waits 3 seconds)
4. Frontend (5173)
```

**Why this order?**
- Blockchain must start first (core service)
- Document service depends on blockchain
- Fitness service depends on blockchain
- Frontend depends on all backends

---

## All Services Status

| Service | Port | URL | Status |
|---------|------|-----|--------|
| Frontend | 5173 | http://localhost:5173 | ✅ |
| Blockchain API | 8000 | http://localhost:8000 | ✅ |
| Blockchain Docs | 8000 | http://localhost:8000/docs | ✅ |
| Document Service | 8001 | http://localhost:8001 | ✅ |
| Fitness Service | 3001 | http://localhost:3001 | ✅ |

---

## Access Your Application

### Main Website
```
http://localhost:5173
```

You'll see:
- Beautiful landing page with white containers
- Hero section with blue accents
- Stats section
- Why Choose HealthChain features
- How It Works steps
- Enterprise-Grade Security section
- Call-to-action buttons

### API Documentation
```
http://localhost:8000/docs
```

Interactive Swagger UI for testing blockchain API endpoints

---

## Troubleshooting

### Port Already in Use

If you get "Address already in use" error:

```powershell
# Find what's using the port (example: port 8000)
netstat -ano | findstr :8000

# Kill the process (replace PID with the number)
taskkill /PID <PID> /F
```

### Service Won't Start

**Blockchain Backend Issues:**
```powershell
# Delete old database and restart
rm private-blockchain/healthchain.db
```

**Document Service Issues:**
```powershell
# Delete old database and restart
rm document-verification-service/documents.db
```

**Frontend Issues:**
```powershell
# Clear cache and reinstall
cd healthchain-frontend
rm -r node_modules
npm install
npm run dev
```

### Redis Connection Errors (Document Service)

This is normal - Redis is optional. The service will work without it.

```
WARNING: Failed to connect to Redis
Service will continue without Redis functionality
```

---

## Stop All Services

### Option 1: Close Individual Windows
Close each terminal window to stop that service.

### Option 2: Kill All Processes
```powershell
# Kill all Node.js processes
taskkill /F /IM node.exe

# Kill all Python processes
taskkill /F /IM python.exe
```

---

## Next Steps

1. Open **http://localhost:5173** in your browser
2. Register a new account
3. Connect MetaMask wallet
4. Link fitness devices
5. Start earning wellness points
6. Submit health claims
7. View blockchain transactions at **http://localhost:8000/docs**

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React)                         │
│              http://localhost:5173                          │
│  - Beautiful landing page                                   │
│  - User registration & login                                │
│  - Dashboard for policies, claims, fitness                  │
│  - MetaMask wallet connection                               │
└─────────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│              Private Blockchain (Python)                    │
│              http://localhost:8000                          │
│  - Manages policies, claims, fitness data                   │
│  - Proof-of-Authority consensus                             │
│  - ECDSA cryptographic signing                              │
│  - Immutable audit trail                                    │
└─────────────────────────────────────────────────────────────┘
         ↓                          ↓                    ↓
    ┌────────────┐         ┌──────────────┐      ┌──────────────┐
    │  Fitness   │         │  Document    │      │  Database    │
    │  Service   │         │  Verification│      │  (SQLite)    │
    │  (Node.js) │         │  (Python)    │      │              │
    │  :3001     │         │  :8001       │      │              │
    └────────────┘         └──────────────┘      └──────────────┘
```

---

## Features Implemented

✅ Beautiful landing page with modern UI
✅ User authentication & registration
✅ Blockchain integration
✅ Fitness device tracking
✅ Document verification
✅ Claims management
✅ Policy management
✅ Wellness rewards system
✅ MetaMask wallet integration
✅ Immutable audit trail
✅ Role-based access control

---

## Support

For issues or questions, refer to:
- `private-blockchain/README.md` - Blockchain documentation
- `private-blockchain/ARCHITECTURE.md` - System architecture
- `STARTUP_GUIDE.md` - Original startup guide
- `START_ALL.md` - Quick reference

