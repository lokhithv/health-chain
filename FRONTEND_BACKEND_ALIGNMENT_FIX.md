# Frontend-Backend Alignment Fix

## Problem
The frontend was calculating wellness points locally instead of calling the backend smart contract API, causing misalignment between frontend UI and backend blockchain logic.

## Solution
Updated the frontend to properly call the backend REST API endpoints to fetch wellness points from the smart contract.

## Changes Made

### 1. ContractsContext.jsx
**Before:** Generated random wellness points locally
```javascript
const randomPoints = Math.floor(Math.random() * 501); // 0-500
const randomEarned = Math.floor(Math.random() * 1001); // 0-1000
```

**After:** Calls backend API to get actual wellness metrics from smart contract
```javascript
const result = await blockchainService.getWellnessMetrics(userId);
return {
  success: true,
  points: {
    currentBalance: result.current_balance || 0,
    totalEarned: result.total_earned || 0,
  }
};
```

### 2. PatientDashboard.jsx
**Before:** Calculated wellness points locally based on fitness data
```javascript
const calculateWellnessPoints = (fitness) => {
  let points = 0;
  points += Math.floor(fitness.steps / 10000) * WELLNESS_THRESHOLDS.POINTS_PER_10K_STEPS;
  points += fitness.workouts * WELLNESS_THRESHOLDS.POINTS_PER_WORKOUT;
  if (fitness.sleepHours >= WELLNESS_THRESHOLDS.HEALTHY_SLEEP_HOURS) {
    points += WELLNESS_THRESHOLDS.POINTS_PER_GOOD_SLEEP;
  }
  return points;
};
```

**After:** Calls backend API to get wellness points from smart contract
```javascript
const points = await getWellnessPoints(fitnessUserId);
setWellnessData({
  points: points?.success ? points.points : { currentBalance: 0, totalEarned: 0 },
  discounts: discounts || [],
  claims: claims?.success ? claims.claims : [],
});
```

## API Flow

### Before (Incorrect)
```
Frontend (Random Calculation)
    ↓
Display to User
    ↓
No connection to Smart Contract
```

### After (Correct)
```
Frontend
    ↓
blockchainService.getWellnessMetrics(userId)
    ↓
Backend REST API (/api/v1/fitness/{userId}/metrics)
    ↓
Smart Contract (WellnessRewards)
    ↓
Returns actual wellness points
    ↓
Display to User
```

## Backend API Endpoints Used

1. **getWellnessMetrics(userId, days = 30)**
   - Endpoint: `/api/v1/fitness/{userId}/metrics?days={days}`
   - Returns: Wellness metrics including current_balance and total_earned
   - Source: Smart contract WellnessRewards contract

2. **getActiveDiscounts(userId)**
   - Endpoint: `/api/v1/fitness/{userId}/active-discounts`
   - Returns: List of active discounts for the user

3. **getClaims(userId)**
   - Endpoint: `/api/v1/claims`
   - Returns: List of claims for the user

## Smart Contract Thresholds (Now Properly Used)

The frontend still maintains the threshold constants for UI purposes:
- **POINTS_PER_10K_STEPS**: 10 points per 10,000 steps
- **POINTS_PER_WORKOUT**: 25 points per workout
- **POINTS_PER_GOOD_SLEEP**: 15 points for ≥7 hours sleep
- **PREMIUM_DISCOUNT_COST**: 100 points to redeem discount
- **MAX_DISCOUNT_PERCENTAGE**: 20% maximum discount

However, the actual wellness points calculation is now done by the smart contract on the backend, not the frontend.

## Benefits

1. **Single Source of Truth**: Wellness points are calculated once by the smart contract
2. **Consistency**: Frontend and backend are always in sync
3. **Security**: Points calculation logic is on the blockchain, not client-side
4. **Accuracy**: No discrepancies between what user sees and what's stored on blockchain
5. **Auditability**: All wellness point calculations are recorded on the blockchain

## Testing

To verify the alignment:
1. Connect wallet to the frontend
2. Dashboard should display wellness points from the backend smart contract
3. When you click "Award Points", it should submit fitness data to the backend
4. The backend will calculate and award points according to smart contract logic
5. Refreshing the page should show the same wellness points (from smart contract)

## Files Modified
- `healthchain-frontend/src/contexts/ContractsContext.jsx`
- `healthchain-frontend/src/pages/PatientDashboard.jsx`
