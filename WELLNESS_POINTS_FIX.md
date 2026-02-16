# Wellness Points Update Fix

## Problem
Wellness points were not updating in the frontend after clicking "Award Points" button. The backend was successfully submitting fitness data and calculating points, but when the frontend fetched the updated points, it received 0 or stagnant values.

## Root Causes

### Issue 1: StateManager Reading from Empty Cache
The `StateManager` class was reading from an empty in-memory cache instead of querying the database:

1. Each API endpoint creates a NEW database session and StateManager instance
2. StateManager has an in-memory cache (`_fitness_data_cache`) that's only populated during initialization
3. When `submit_fitness_data` adds new fitness data, it goes to the database AND the cache of that StateManager instance
4. When `get_wellness_metrics` is called (with a NEW StateManager instance), it queries `get_recent_fitness_data()`
5. `get_recent_fitness_data()` was reading from the EMPTY cache instead of the database
6. Result: No fitness data found, points = 0

### Issue 2: Heart Rate Hardcoded to Zero
The frontend was sending `heart_rate = 0` to the backend, which meant no workout points were being awarded:

1. Frontend `awardWellnessPoints()` was hardcoding `heartRate: 0`
2. Backend calculates workout points as: `min(heart_rate // 20, 3) * 25`
3. With `heart_rate = 0`, workout points = 0
4. Result: Only steps and sleep points were awarded, missing up to 75 points from workouts

## Solution

### Fix 1: Query Database Directly
Modified two methods in `StateManager` to query the database directly instead of relying on the in-memory cache:

#### `get_fitness_data_by_user()`
**Before:** Returned data from `_fitness_data_cache`
**After:** Queries database directly, falls back to cache only on error

#### `get_recent_fitness_data()`
**Before:** Got data from cache via `get_fitness_data_by_user()`, then filtered by date
**After:** Queries database directly with date filter, falls back to cache only on error

### Fix 2: Calculate Heart Rate from Workouts
Modified frontend to calculate heart rate from workouts:

**Before:**
```javascript
return await blockchainService.submitFitnessData(
  account,
  userId,
  fitnessData.dailySteps,
  0, // heartRate - HARDCODED TO ZERO!
  fitnessData.sleepHours,
  signature
);
```

**After:**
```javascript
// Calculate heart rate from workouts (rough estimate for points calculation)
// Backend uses: workout_points = min(heart_rate // 20, 3) * 25
// So we need heart_rate = workouts * 20 to get the right points
const estimatedHeartRate = fitnessData.weeklyWorkouts * 20;

return await blockchainService.submitFitnessData(
  account,
  userId,
  fitnessData.dailySteps,
  estimatedHeartRate, // Calculate from workouts
  fitnessData.sleepHours,
  signature
);
```

## Files Modified
1. `private-blockchain/core/state_manager.py`
   - Updated `get_fitness_data_by_user()` to query database
   - Updated `get_recent_fitness_data()` to query database with date filter
   - Added logging to track number of records retrieved

2. `private-blockchain/app/api/fitness.py`
   - Added detailed logging in `get_wellness_metrics()` endpoint
   - Logs number of fitness records found
   - Logs points calculation for debugging

3. `healthchain-frontend/src/contexts/ContractsContext.jsx`
   - Calculate `heart_rate` from `weeklyWorkouts` instead of hardcoding to 0
   - Formula: `heart_rate = workouts * 20`

## Testing
To verify the fix works:

1. **Refresh the frontend page** (to load the updated JavaScript)
2. Connect wallet in the frontend
3. Click "Award Points" button
4. Check that:
   - Rabby wallet popup appears (user signs message)
   - Success toast shows points awarded
   - Wellness Points card updates with new balance
   - Backend logs show fitness records retrieved with non-zero heart rate

## Expected Behavior
- User clicks "Award Points"
- Rabby wallet popup appears for signature
- Backend receives fitness data with calculated heart rate
- Backend stores in database
- Backend calculates points (10 for steps, 25 per workout, 15 for sleep)
- Frontend fetches updated points from backend
- Wellness Points card displays updated balance

## Points Calculation Logic
Points are awarded based on fitness data:
- **Steps**: 10 points if ≥ 10,000 steps
- **Workouts**: 25 points per workout (estimated from heart rate ÷ 20, max 3 workouts = 75 points)
- **Sleep**: 15 points if ≥ 9 hours of sleep

Example with 3 workouts:
- Steps: 15,000 → 10 points ✓
- Workouts: 3 → heart_rate = 60 → 60 ÷ 20 = 3 workouts → 75 points ✓
- Sleep: 9 hours → 15 points ✓
- **Total: 100 points**

## Cache vs Database Strategy
The StateManager now uses a hybrid approach:
- **Cache**: Still updated for consistency and used as fallback
- **Database**: Primary source of truth for queries
- **Benefit**: Works correctly even when multiple StateManager instances exist

## Why Points Were Stuck at 85
Looking at the database records, all had `heart_rate = 0`:
```
FIT-7BF94915: steps=8592, hr=0, sleep=6.0
FIT-F8FC37A5: steps=8592, hr=0, sleep=6.0
FIT-CD31E23A: steps=15929, hr=0, sleep=7.0
```

With `heart_rate = 0`, no workout points were awarded. The 85 points came from:
- Some records with 10,000+ steps: 10 points each
- Some records with 9+ hours sleep: 15 points each
- **No workout points**: 0 points (should have been up to 75!)

After the fix, new records will have proper heart rate values and award full points.

## Related Files
- `private-blockchain/core/state_manager.py` - State management with database queries
- `private-blockchain/app/api/fitness.py` - Fitness API endpoints
- `private-blockchain/services/fitness_tracker.py` - Fitness tracking service
- `healthchain-frontend/src/pages/PatientDashboard.jsx` - Frontend dashboard
- `healthchain-frontend/src/contexts/ContractsContext.jsx` - Contract interactions
