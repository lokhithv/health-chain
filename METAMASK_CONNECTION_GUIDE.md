# MetaMask Connection Guide - HealthChain

## Problem Summary
MetaMask was connecting to the wrong chain ID (1337 instead of 10) due to:
1. Old RPC URL configuration (localhost:8545 instead of localhost:8000)
2. Cached network configuration in MetaMask
3. Chain ID mismatch between frontend and backend

## What Was Fixed
✓ Updated all RPC URLs from `http://localhost:8545` to `http://localhost:8000`
✓ Removed all references to chain ID 1337 from the codebase
✓ Improved network switching logic in WalletContext.jsx
✓ Added better error handling and logging

## Step-by-Step Connection Process

### Step 1: Clean MetaMask Configuration
1. Open MetaMask extension
2. Click the network dropdown (top-left, currently shows your network)
3. Look for "Localhost 8545" or any "HealthChain" networks
4. **Delete ALL localhost networks** by clicking the three dots and selecting "Delete"
5. Confirm deletion

### Step 2: Clear Browser Cache (Optional but Recommended)
1. Press `Ctrl+Shift+Delete` (Windows) or `Cmd+Shift+Delete` (Mac)
2. Select "Cookies and other site data"
3. Select "All time"
4. Click "Clear data"
5. Refresh the page

### Step 3: Ensure Backend is Running
Before connecting, make sure the blockchain backend is running:
```powershell
# In private-blockchain directory
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 4: Connect Wallet
1. Go to the HealthChain frontend (http://localhost:5173)
2. Click "Connect Wallet" button in the navbar
3. MetaMask will show a popup asking to connect
4. Select your account and click "Connect"
5. MetaMask will ask to add the HealthChain Quorum network
6. Click "Approve" to add the network
7. MetaMask will ask to switch to the new network
8. Click "Switch network"

### Step 5: Verify Connection
After connecting, you should see:
- ✓ Your wallet address in the navbar (shortened format)
- ✓ Chain ID: 10 (shown in console logs)
- ✓ Network name: "HealthChain Quorum"
- ✓ RPC URL: http://localhost:8000

## Troubleshooting

### Issue: MetaMask Still Shows Wrong Chain ID
**Solution:**
1. Open browser DevTools (F12)
2. Go to Console tab
3. Look for logs starting with "✓" or "⚠"
4. Check what chain ID is being reported
5. If still wrong, repeat Step 1 (delete all localhost networks)

### Issue: "Network Not Found" Error
**Solution:**
1. This is normal - the network doesn't exist in MetaMask yet
2. Click "Approve" when MetaMask asks to add the network
3. The network will be added automatically

### Issue: Connection Fails with "RPC Error"
**Solution:**
1. Verify backend is running on port 8000
2. Check that no firewall is blocking localhost:8000
3. Try restarting the backend service
4. Clear MetaMask cache and try again

### Issue: Wrong RPC URL in MetaMask
**Solution:**
1. Open MetaMask Settings
2. Go to Networks
3. Find "HealthChain Quorum"
4. Edit the network
5. Change RPC URL to: `http://localhost:8000`
6. Save and refresh the page

## Console Logs to Expect

When connecting successfully, you should see these logs in the browser console:

```
✓ Wallet connected: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Current network - Chain ID: 10 Name: unknown
✓ Already on correct network (Chain ID: 10)
```

If network needs to be added:

```
⚠ Wrong network! Current: 1, Expected: 10
Attempting to switch to HealthChain Quorum...
Network not found in MetaMask, adding HealthChain Quorum...
✓ HealthChain Quorum network added successfully
✓ Successfully switched to newly added HealthChain Quorum
```

## Network Details

**Network Name:** HealthChain Quorum
**Chain ID:** 10 (0xa in hex)
**RPC URL:** http://localhost:8000
**Currency:** ETH
**Block Explorer:** None (local network)

## Files Modified

1. `healthchain-frontend/src/contexts/WalletContext.jsx` - Improved network switching logic
2. `healthchain-frontend/src/components/WalletConnection.jsx` - Removed chain ID 1337 reference
3. `healthchain-frontend/src/contexts/ContractsContext.jsx` - Simplified network handling
4. `healthchain-frontend/src/components/MetaMaskConnector.jsx` - Updated RPC URL
5. `healthchain-frontend/src/pages/IntegrationTest.jsx` - Updated chain ID and RPC URL references

## Next Steps

After successfully connecting:
1. You should see your wallet address in the navbar
2. You can navigate to Patient Dashboard
3. The dashboard will fetch data from the blockchain backend
4. All API calls will use the correct RPC URL

If you still experience issues, check the browser console (F12) for detailed error messages.
