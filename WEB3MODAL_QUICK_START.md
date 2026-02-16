# Web3Modal Quick Start - HealthChain

## What Changed?
✓ Replaced MetaMask with Web3Modal (WalletConnect)
✓ No more manual network switching
✓ Works with multiple wallet providers
✓ Better UX and mobile support

## Installation Complete ✓
All packages installed:
- @web3modal/ethers
- @web3modal/react

## 3-Step Setup

### Step 1: Start Backend
```powershell
cd private-blockchain
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 2: Start Frontend
```powershell
cd healthchain-frontend
npm run dev
```

### Step 3: Connect Wallet
1. Open http://localhost:5173
2. Click wallet button in navbar
3. Select wallet provider (MetaMask, WalletConnect, etc.)
4. Approve connection
5. Done! ✓

## What You'll See

### Before Connection
```
[Wallet Button] in navbar
```

### After Connection
```
[0xf39F...2266] [Disconnect] in navbar
```

## Supported Wallets

- MetaMask
- WalletConnect (mobile wallets)
- Coinbase Wallet
- Brave Wallet
- And more...

## Network Details

```
Name: HealthChain Quorum
Chain ID: 10
RPC: http://localhost:8000
```

Automatically added on first connection.

## Files Changed

| File | Change |
|------|--------|
| App.jsx | Use Web3ModalProvider |
| Navbar.jsx | Add Web3ModalButton |
| ContractsContext.jsx | Use useWeb3Modal |

## Files Created

| File | Purpose |
|------|---------|
| Web3ModalContext.jsx | Wallet context |
| Web3ModalButton.jsx | Connection button |

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Button not showing | Check Web3ModalProvider in App.jsx |
| Connection fails | Verify backend on port 8000 |
| Wrong chain | Manually add network in wallet |
| RPC error | Restart backend |

## Next Steps

1. Start backend
2. Start frontend
3. Click wallet button
4. Select wallet
5. Approve connection
6. Navigate to Patient Dashboard
7. Test functionality

## Key Differences from MetaMask

| Feature | MetaMask | Web3Modal |
|---------|----------|-----------|
| Setup | Manual | Automatic |
| Network Switch | Manual | Automatic |
| Mobile | Limited | Full support |
| Wallets | MetaMask only | Multiple |
| UX | Complex | Simple |

## Console Logs

You'll see:
```
✓ Web3Modal connected: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Chain ID: 10
```

## API Usage

```javascript
import { useWeb3Modal } from '../contexts/Web3ModalContext';

const { account, isConnected, provider, signer } = useWeb3Modal();
```

## That's It!

Web3Modal handles everything:
- ✓ Wallet connection
- ✓ Network management
- ✓ Account switching
- ✓ Disconnection

No custom code needed!

## Support

- Check browser console (F12) for errors
- Verify backend is running
- Try different wallet provider
- Clear cache and refresh

**Ready to go!**
