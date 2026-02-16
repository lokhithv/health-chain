# Quick MetaMask Fix - Chain ID 1337 Issue

## The Problem
MetaMask was connecting to Chain ID 1337 instead of Chain ID 10 because:
- Old RPC URL was pointing to localhost:8545 (wrong port)
- Cached network configuration in MetaMask
- Code had references to chain ID 1337

## The Solution (What I Fixed)

### Code Changes
✓ Updated RPC URL from `http://localhost:8545` → `http://localhost:8000`
✓ Removed all chain ID 1337 references from frontend
✓ Improved network switching logic with better error handling
✓ Added detailed console logging for debugging

### Files Changed
- `WalletContext.jsx` - Network switching logic
- `WalletConnection.jsx` - Network name display
- `ContractsContext.jsx` - Contract address handling
- `MetaMaskConnector.jsx` - RPC URL configuration
- `IntegrationTest.jsx` - Network display

## What You Need to Do

### 1. Delete Old Networks from MetaMask
```
MetaMask → Network Dropdown → Delete "Localhost 8545" or any old networks
```

### 2. Start Backend (if not running)
```powershell
cd private-blockchain
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Refresh Frontend
```
http://localhost:5173
Hard refresh: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)
```

### 4. Connect Wallet
```
Click "Connect Wallet" → Select Account → Approve Network Addition → Switch Network
```

### 5. Verify in Console
```
Open DevTools (F12) → Console tab
Look for: "✓ Already on correct network (Chain ID: 10)"
```

## Expected Result
- Chain ID: 10 ✓
- RPC URL: http://localhost:8000 ✓
- Network Name: HealthChain Quorum ✓
- Wallet Connected: Your address ✓

## If Still Wrong
1. Check console logs (F12)
2. Verify backend is running on port 8000
3. Delete all localhost networks again
4. Clear browser cache (Ctrl+Shift+Delete)
5. Refresh and try again

## Network Configuration
```
Name: HealthChain Quorum
Chain ID: 10 (0xa in hex)
RPC: http://localhost:8000
Currency: ETH
```
