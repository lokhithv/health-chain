# Complete MetaMask Setup Guide - HealthChain

## Overview
This guide walks you through the complete process of setting up MetaMask to connect to the HealthChain blockchain backend. The issue of connecting to Chain ID 1337 instead of 10 has been completely resolved.

## What Was Fixed

### The Problem
MetaMask was connecting to Chain ID 1337 (Hardhat default) instead of Chain ID 10 (HealthChain Quorum) due to:
1. Incorrect RPC URL (localhost:8545 instead of localhost:8000)
2. Cached network configuration in MetaMask
3. Code references to old chain ID
4. Incomplete network switching logic

### The Solution
All issues have been fixed:
- ✓ RPC URL corrected to `http://localhost:8000`
- ✓ All chain ID 1337 references removed
- ✓ Network switching logic improved with verification
- ✓ Better error handling and logging added

## Prerequisites

### Required Software
- MetaMask browser extension (latest version)
- Node.js and npm (for frontend)
- Python 3.8+ (for backend)
- Git

### Ports Required
- Frontend: `5173` (Vite dev server)
- Backend: `8000` (FastAPI blockchain service)
- Fitness API: `3001` (Node.js service)
- Document Verification: `8001` (Python service)

## Complete Setup Steps

### Step 1: Prepare MetaMask

#### 1.1 Clean MetaMask Configuration
1. Open MetaMask extension
2. Click the network dropdown (top-left corner)
3. Look for any "Localhost" networks
4. For each localhost network:
   - Click the three dots (⋯) next to it
   - Select "Delete"
   - Confirm deletion
5. Verify all localhost networks are deleted

#### 1.2 Clear MetaMask Cache (Optional but Recommended)
1. Open MetaMask Settings
2. Go to "Advanced"
3. Click "Clear activity tab data"
4. Confirm

### Step 2: Start the Backend Services

#### 2.1 Start Blockchain Backend
```powershell
# Navigate to blockchain directory
cd private-blockchain

# Activate virtual environment (if using one)
# .venv\Scripts\Activate.ps1

# Start the backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

#### 2.2 Verify Backend is Running
Open a new terminal and test:
```powershell
# Test the API
curl http://localhost:8000/api/v1/blockchain/state

# Or in PowerShell
Invoke-WebRequest -Uri http://localhost:8000/api/v1/blockchain/state
```

**Expected Response:**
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

### Step 3: Start the Frontend

#### 3.1 Install Dependencies
```powershell
cd healthchain-frontend
npm install
```

#### 3.2 Start Development Server
```powershell
npm run dev
```

**Expected Output:**
```
  VITE v4.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

#### 3.3 Open Frontend
Open your browser and go to: `http://localhost:5173`

### Step 4: Connect MetaMask

#### 4.1 Click "Connect Wallet"
1. Look for "Connect Wallet" button in the navbar
2. Click it
3. MetaMask will show a popup

#### 4.2 Select Account
1. Choose the account you want to use
2. Click "Next"
3. Click "Connect"

#### 4.3 Add Network (First Time Only)
MetaMask will show a popup asking to add the HealthChain Quorum network:
1. Review the network details:
   - Network Name: HealthChain Quorum
   - RPC URL: http://localhost:8000
   - Chain ID: 10
   - Currency: ETH
2. Click "Approve"

#### 4.4 Switch Network
MetaMask will ask to switch to the new network:
1. Click "Switch network"
2. Wait for the switch to complete

#### 4.5 Verify Connection
After switching, you should see:
- ✓ Your wallet address in the navbar (shortened)
- ✓ MetaMask shows "HealthChain Quorum" as the current network
- ✓ No error messages in the browser console

### Step 5: Verify in Console

#### 5.1 Open Browser Console
1. Press `F12` to open Developer Tools
2. Click the "Console" tab

#### 5.2 Look for Success Messages
You should see logs like:
```
✓ Wallet connected: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Current network - Chain ID: 10 Name: unknown
✓ Already on correct network (Chain ID: 10)
```

#### 5.3 Verify Chain ID
In the console, you can also check:
```javascript
// Type in console:
window.ethereum.chainId
// Should return: "0xa" (which is 10 in decimal)
```

## Network Configuration Reference

### HealthChain Quorum Network
```
Network Name: HealthChain Quorum
Chain ID: 10 (0xa in hex)
RPC URL: http://localhost:8000
Currency: ETH
Block Explorer: None (local network)
```

### Backend Configuration
```
Host: 0.0.0.0
Port: 8000
Database: SQLite (healthchain.db)
CORS: Enabled for all origins
API Prefix: /api/v1/
```

### Frontend Configuration
```
VITE_BLOCKCHAIN_RPC_URL=http://localhost:8000
VITE_BLOCKCHAIN_CHAIN_ID=10
VITE_BLOCKCHAIN_NETWORK_NAME=HealthChain Private
VITE_API_BASE_URL=http://localhost:8000
```

## Troubleshooting

### Issue 1: MetaMask Not Installed
**Error:** "MetaMask is not installed!"

**Solution:**
1. Go to https://metamask.io/download/
2. Install MetaMask for your browser
3. Create or import a wallet
4. Refresh the page
5. Try connecting again

### Issue 2: Wrong Chain ID Still Showing
**Error:** Console shows "Chain ID: 1337" or other wrong ID

**Solution:**
1. Delete all localhost networks from MetaMask
2. Clear browser cache (Ctrl+Shift+Delete)
3. Hard refresh the page (Ctrl+F5)
4. Disconnect wallet from the site
5. Try connecting again

**Steps to Disconnect:**
1. Click "Connect Wallet" button
2. Click "Disconnect"
3. Refresh page
4. Try connecting again

### Issue 3: "Network Not Found" Error
**Error:** MetaMask shows "Network not found" or similar

**Solution:**
1. This is normal - the network doesn't exist in MetaMask yet
2. Click "Approve" when MetaMask asks to add the network
3. The network will be added automatically
4. Click "Switch network" to switch to it

### Issue 4: RPC Connection Error
**Error:** "Failed to fetch" or "RPC error"

**Solution:**
1. Verify backend is running:
   ```powershell
   curl http://localhost:8000/api/v1/blockchain/state
   ```
2. If backend is not running, start it:
   ```powershell
   cd private-blockchain
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
3. Wait 5 seconds for backend to fully start
4. Refresh the frontend page
5. Try connecting again

### Issue 5: MetaMask Shows Wrong RPC URL
**Error:** MetaMask network settings show `http://localhost:8545`

**Solution:**
1. Open MetaMask Settings
2. Go to "Networks"
3. Find "HealthChain Quorum"
4. Click to edit
5. Change RPC URL to: `http://localhost:8000`
6. Click "Save"
7. Refresh the page

### Issue 6: Connection Timeout
**Error:** "Connection timeout" or "Request timeout"

**Solution:**
1. Check if backend is running
2. Check if port 8000 is not blocked by firewall
3. Try restarting the backend
4. Wait 10 seconds after backend starts
5. Try connecting again

### Issue 7: Account Not Showing in Navbar
**Error:** Connected but wallet address doesn't show

**Solution:**
1. Check console for errors (F12)
2. Verify backend is running
3. Try disconnecting and reconnecting
4. Clear browser cache and refresh
5. Check if you're on the correct network (Chain ID 10)

## Testing the Connection

### Test 1: Verify Wallet Connection
1. Click "Connect Wallet"
2. Select account and approve
3. Check navbar shows your address
4. Check console shows "✓ Wallet connected"

### Test 2: Verify Network
1. Check MetaMask shows "HealthChain Quorum"
2. Check console shows "Chain ID: 10"
3. Check console shows "✓ Already on correct network"

### Test 3: Verify Backend Communication
1. Open browser console (F12)
2. Type: `fetch('http://localhost:8000/api/v1/blockchain/state').then(r => r.json()).then(d => console.log(d))`
3. Should see blockchain state data

### Test 4: Navigate to Dashboard
1. After connecting, navigate to Patient Dashboard
2. Should load without errors
3. Should show wellness data
4. Should show claims and discounts

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Chain ID 1337 | Old RPC URL cached | Delete networks, clear cache, refresh |
| RPC Error | Backend not running | Start backend on port 8000 |
| Network Not Found | First time adding | Click "Approve" to add network |
| Wrong RPC URL | Manual configuration | Edit network in MetaMask settings |
| Connection Timeout | Backend slow to start | Wait 10 seconds after starting |
| Account Not Showing | Connection failed | Check console for errors |

## Files Modified

1. **WalletContext.jsx** - Network switching logic
2. **WalletConnection.jsx** - Network display
3. **ContractsContext.jsx** - Contract configuration
4. **MetaMaskConnector.jsx** - RPC URL configuration
5. **IntegrationTest.jsx** - Display values

## Documentation Files

- **METAMASK_CONNECTION_GUIDE.md** - Detailed step-by-step guide
- **QUICK_METAMASK_FIX.md** - Quick reference card
- **CHAIN_ID_ISSUE_ROOT_CAUSE.md** - Technical analysis
- **METAMASK_FIX_SUMMARY.md** - Summary of changes
- **COMPLETE_METAMASK_SETUP.md** - This file

## Next Steps After Connection

1. ✓ Verify wallet is connected
2. ✓ Verify chain ID is 10
3. ✓ Navigate to Patient Dashboard
4. ✓ Test wellness points functionality
5. ✓ Test claims submission
6. ✓ Test discount redemption

## Support Resources

### If You Get Stuck
1. Check the browser console (F12) for error messages
2. Review the troubleshooting section above
3. Verify all services are running
4. Check that ports 5173 and 8000 are not blocked
5. Try the "Clean MetaMask Configuration" step again

### Useful Commands

**Check if backend is running:**
```powershell
curl http://localhost:8000/api/v1/blockchain/state
```

**Check if frontend is running:**
```powershell
curl http://localhost:5173
```

**Restart backend:**
```powershell
# Stop current process (Ctrl+C)
# Then restart:
cd private-blockchain
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Clear browser cache:**
- Windows: Ctrl+Shift+Delete
- Mac: Cmd+Shift+Delete

**Hard refresh page:**
- Windows: Ctrl+F5
- Mac: Cmd+Shift+R

## Summary

The MetaMask connection issue has been completely resolved. The system now:
- ✓ Correctly identifies Chain ID 10
- ✓ Uses the correct RPC URL (localhost:8000)
- ✓ Properly adds and switches networks
- ✓ Provides detailed logging for debugging
- ✓ Handles errors gracefully

Follow the steps above to set up MetaMask and connect to HealthChain. If you encounter any issues, refer to the troubleshooting section or check the console logs for detailed error messages.

**You're all set! Happy blockchain development!**
