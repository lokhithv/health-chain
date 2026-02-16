# Wellness Points Testing Guide

## Overview
This guide explains how to test the wellness points feature and verify that the private blockchain is working correctly.

## Important: No Rabby Wallet Popup Expected! ✓

**This is CORRECT behavior:**
- When you click "Award Points", you should **NOT** see a Rabby wallet popup
- The backend validator automatically signs all transactions
- Rabby wallet is only used for connecting/identifying your account
- This is how private blockchains work - centralized transaction signing

## Testing Steps

### 1. Start All Services
Make sure all services are running:
```powershell
.\START_ALL_SERVICES.ps1
```

### 2. Connect Wallet
1. Open the frontend: http://localhost:5173
2. Login with your credentials
3. Click "Connect Wallet" button
4. Connect your Rabby wallet (or any Web3 wallet)
5. Verify wallet shows as connected

### 3. Award Wellness Points
1. Look at the 4 stat cards at the top:
   - Steps Today: Shows random steps (5,000-20,000)
   - Weekly Workouts: Shows random workouts (1-7)
   - Sleep Last Night: Shows random sleep hours (5-9)
   - **Wellness Points: Should show 0 initially**

2. Click the "Award Points" button

3. **Expected behavior:**
   - NO Rabby wallet popup (this is correct!)
   - Success toast appears showing:
     - Points earned (e.g., "Earned 25 points")
     - Transaction ID (e.g., "TX: a1b2c3d4...")
   - **Wellness Points card updates** with new balance
   - Premium Adjustment section appears

### 4. Verify Points Calculation

Points are awarded based on your fitness data:

| Activity | Threshold | Points Awarded |
|----------|-----------|----------------|
| Steps | 10,000+ steps | 10 points |
| Workouts | Estimated from heart rate | 25 points per workout |
| Sleep | 9+ hours | 15 points |

**Example scenarios:**

**Scenario A: High Activity**
- Steps: 15,000 → 10 points ✓
- Workouts: 5 → ~75 points ✓
- Sleep: 9 hours → 15 points ✓
- **Total: ~100 points**

**Scenario B: Moderate Activity**
- Steps: 12,000 → 10 points ✓
- Workouts: 3 → ~50 points ✓
- Sleep: 7 hours → 0 points ✗
- **Total: ~60 points**

**Scenario C: Low Activity**
- Steps: 6,000 → 0 points ✗
- Workouts: 1 → ~25 points ✓
- Sleep: 6 hours → 0 points ✗
- **Total: ~25 points**

### 5. Verify Premium Adjustment

After awarding points, the Premium Adjustment section should appear showing:

**Tier Calculation:**
- **PLATINUM (20% off):** 15,000+ steps + 5+ workouts + 9+ hours sleep
- **GOLD (15% off):** 10,000+ steps + 3+ workouts
- **SILVER (10% off):** 3+ workouts + 9+ hours sleep
- **BRONZE (5% off):** 1+ workout + basic activity
- **INACTIVE (0% off):** Below all thresholds

**Premium Breakdown:**
- Base Premium: ₹8,300/month
- Your Tier: (e.g., GOLD)
- Adjustment: (e.g., -15%)
- Your Premium: (e.g., ₹7,055/month)
- Monthly Savings: (e.g., ₹1,245)
- Annual Savings: (e.g., ₹14,940)

### 6. Verify Transaction Signing

The success toast shows a truncated transaction ID (e.g., "TX: a1b2c3d4..."). This proves:

1. **Transaction was created** on the blockchain
2. **Backend validator signed it** (not your Rabby wallet)
3. **Transaction is immutable** and auditable
4. **Blockchain is working** correctly

## Troubleshooting

### Issue: Wellness Points Not Updating

**Check:**
1. Is the backend running? (http://localhost:8000/health)
2. Did you see the success toast?
3. Wait 1-2 seconds and check the Wellness Points card again
4. Try refreshing the page

**Debug:**
Open browser console (F12) and look for:
```
getWellnessPoints result: { current_balance: X, total_earned: Y }
```

### Issue: Premium Adjustment Not Showing

**Check:**
1. Is your wallet connected? (Check top-right corner)
2. Did you click "Award Points" first?
3. The section only appears AFTER points are awarded

### Issue: "Failed to submit fitness data" Error

**Check:**
1. Backend logs: `private-blockchain/logs/blockchain.log`
2. Database connection: Is SQLite file accessible?
3. Transaction nonce: Backend should auto-calculate this

## Backend Transaction Flow

When you click "Award Points", here's what happens:

1. **Frontend** sends fitness data to backend API
2. **Backend** calculates next transaction nonce
3. **Backend** creates transaction with fitness data
4. **Backend validator** signs transaction with private key
5. **Backend** adds transaction to blockchain
6. **Backend** calculates wellness points earned
7. **Backend** returns: `{ transaction_id, pointsAwarded }`
8. **Frontend** displays success message with TX ID
9. **Frontend** fetches updated points from backend
10. **Frontend** updates Wellness Points card

## API Endpoints Used

- `POST /api/v1/fitness` - Submit fitness data & award points
- `GET /api/v1/fitness/{userId}/metrics` - Get wellness points balance

## Expected Console Output

**Frontend (Browser Console):**
```
=== getWellnessPoints Debug ===
account: 0x1234...
userId: fitness_0x1234...
getWellnessPoints result: { current_balance: 100, total_earned: 100 }
```

**Backend (Terminal/Logs):**
```
INFO: Fitness data submitted successfully for user fitness_0x1234...
INFO: Transaction a1b2c3d4... added to blockchain
INFO: Points awarded: 100
```

## Success Criteria

✓ Wallet connects without errors
✓ "Award Points" button works (no Rabby popup)
✓ Success toast shows points earned and TX ID
✓ Wellness Points card updates with new balance
✓ Premium Adjustment section appears
✓ Tier and savings are calculated correctly
✓ No console errors

## Next Steps

Once wellness points are working:
1. Test "Redeem Discount" button (requires 100+ points)
2. Test "Submit Claim" button (requires points awarded first)
3. Verify claim submission works
4. Check blockchain state: http://localhost:8000/api/v1/blockchain/state

## Questions?

If you see unexpected behavior:
1. Check browser console for errors
2. Check backend logs: `private-blockchain/logs/blockchain.log`
3. Verify all services are running
4. Try restarting services with `.\START_ALL_SERVICES.ps1`
