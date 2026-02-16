# Chain ID 1337 Issue - Root Cause Analysis

## Timeline of the Issue

### What Happened
1. MetaMask was connecting to Chain ID 1337 instead of Chain ID 10
2. Even after deleting the Localhost 8545 network, it still connected to wrong chain
3. The `switchToQuorum()` function was supposed to fix it but didn't work

### Why It Happened

#### Root Cause #1: Wrong RPC URL
The frontend was configured to use `http://localhost:8545` as the RPC URL:
- **File:** `MetaMaskConnector.jsx`
- **Issue:** Port 8545 is the default Hardhat/Ganache port, not our backend
- **Our Backend:** Runs on port 8000
- **Result:** MetaMask couldn't connect to the correct backend

#### Root Cause #2: Cached Network Configuration
MetaMask stores network configurations locally:
- When you add a network with wrong RPC URL, it gets cached
- Even if you delete the network, MetaMask might remember it
- When reconnecting, it tries to use the cached configuration
- **Result:** Chain ID mismatch persists

#### Root Cause #3: Code References to Chain ID 1337
Multiple files had hardcoded references to chain ID 1337:
- `WalletConnection.jsx` - Network name mapping
- `ContractsContext.jsx` - Contract address switching
- `MetaMaskConnector.jsx` - Network configuration
- `IntegrationTest.jsx` - Display text
- **Result:** Code was treating 1337 as a valid network

#### Root Cause #4: Incomplete Network Switching Logic
The original `switchToQuorum()` function:
- Tried to switch to chain ID 10
- If network didn't exist, it added the network
- But didn't verify the switch actually happened
- Didn't update the state after switching
- **Result:** Network was added but not actually switched to

## The Fix

### Fix #1: Correct RPC URL
```javascript
// Before
rpcUrls: ["http://localhost:8545"]

// After
rpcUrls: ["http://localhost:8000"]
```

### Fix #2: Remove Chain ID 1337 References
Removed all switch cases for chain ID 1337:
```javascript
// Before
case 1337: // Quorum Development Network
  return { ... };

// After
// Only handle chain ID 10
```

### Fix #3: Improved Network Switching Logic
```javascript
// Before: Just tried to switch, didn't verify
await window.ethereum.request({
  method: "wallet_switchEthereumChain",
  params: [{ chainId: "0xa" }],
});

// After: Switch, verify, and update state
await window.ethereum.request({
  method: "wallet_switchEthereumChain",
  params: [{ chainId: "0xa" }],
});
// Verify the switch
const provider = new ethers.providers.Web3Provider(window.ethereum);
const network = await provider.getNetwork();
setChainId(network.chainId);
```

### Fix #4: Better Error Handling
Added specific error code handling:
- Error 4902: Network doesn't exist → Add it
- Error 4001: User rejected → Log warning
- Other errors: Log and handle gracefully

### Fix #5: Improved Logging
Added detailed console logs with status indicators:
```javascript
console.log("✓ Successfully switched to HealthChain Quorum (Chain ID: 10)");
console.warn("⚠ Wrong network! Current: ${network.chainId}, Expected: 10");
```

## Why MetaMask Was Confused

### Scenario 1: First Connection
1. User clicks "Connect Wallet"
2. MetaMask shows account selection
3. Frontend tries to add network with RPC URL `http://localhost:8545`
4. MetaMask adds network but can't connect (wrong port)
5. MetaMask falls back to a default network (Chain ID 1337)
6. User sees wrong chain ID

### Scenario 2: Reconnection After Deletion
1. User deletes "Localhost 8545" network from MetaMask
2. User clicks "Connect Wallet" again
3. Frontend tries to add network again with same wrong RPC URL
4. MetaMask can't connect to port 8545
5. MetaMask uses cached configuration or falls back to default
6. User still sees wrong chain ID

## How the Fix Works

### New Connection Flow
1. User clicks "Connect Wallet"
2. Frontend requests account access
3. Frontend checks current chain ID
4. If not chain ID 10:
   - Try to switch to chain ID 10
   - If network doesn't exist (error 4902):
     - Add network with correct RPC URL `http://localhost:8000`
     - Switch to the newly added network
     - Verify the switch by checking network info
5. Update state with correct chain ID
6. User sees correct chain ID 10

### Why It Works Now
- ✓ RPC URL points to correct port (8000)
- ✓ Network configuration is correct
- ✓ No references to chain ID 1337
- ✓ Network switch is verified
- ✓ State is updated after switch
- ✓ Detailed logging helps debug issues

## Prevention for Future

### Best Practices
1. Always verify RPC URLs match your backend port
2. Remove old network references from code
3. Verify network switches actually happen
4. Update state after network changes
5. Add detailed logging for debugging
6. Test with fresh MetaMask configuration

### Configuration Checklist
- [ ] Backend running on correct port (8000)
- [ ] Frontend RPC URL matches backend port
- [ ] Chain ID is consistent (10)
- [ ] No hardcoded references to old chain IDs
- [ ] Network switching logic includes verification
- [ ] Error handling covers all cases
- [ ] Logging is detailed and helpful

## Files Modified

1. **WalletContext.jsx**
   - Improved `switchToQuorum()` with verification
   - Better error handling with specific error codes
   - Detailed logging with status indicators
   - State update after network switch

2. **WalletConnection.jsx**
   - Removed chain ID 1337 from network name mapping
   - Only handles chain ID 10 and Ethereum Mainnet

3. **ContractsContext.jsx**
   - Simplified network handling
   - Removed chain ID 1337 and 31337 cases
   - All networks use same configuration

4. **MetaMaskConnector.jsx**
   - Updated RPC URL from localhost:8545 to localhost:8000
   - Updated network configuration display

5. **IntegrationTest.jsx**
   - Updated chain ID display from 1337 to 10
   - Updated RPC URL display from 8545 to 8000

## Testing the Fix

### Manual Testing Steps
1. Delete all localhost networks from MetaMask
2. Clear browser cache
3. Refresh frontend
4. Click "Connect Wallet"
5. Check console logs for "✓ Already on correct network (Chain ID: 10)"
6. Verify wallet address shows in navbar
7. Check MetaMask shows Chain ID 10

### Expected Console Output
```
✓ Wallet connected: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Current network - Chain ID: 10 Name: unknown
✓ Already on correct network (Chain ID: 10)
```

## Summary

The chain ID 1337 issue was caused by a combination of:
1. Wrong RPC URL (port 8545 instead of 8000)
2. Cached network configuration in MetaMask
3. Code references to old chain ID
4. Incomplete network switching logic

All issues have been fixed by:
1. Correcting RPC URLs
2. Removing old chain ID references
3. Improving network switching with verification
4. Adding detailed error handling and logging

The system should now correctly connect to Chain ID 10 on the first try.
