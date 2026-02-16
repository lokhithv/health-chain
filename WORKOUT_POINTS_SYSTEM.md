# Workout Points System - Tiered Rewards

## Overview
The workout points system has been updated to make it more challenging and rewarding for users who maintain consistent workout routines.

## New Tiered System

### Points Breakdown

| Workouts per Week | Points Earned | Difficulty |
|-------------------|---------------|------------|
| 0 workouts | 0 points | - |
| 1 workout | 2 points | Easy |
| 2 workouts | 4 points | Moderate |
| 3 workouts | 6 points | Good |
| 4 workouts | 8 points | Very Good |
| 5 workouts | 10 points | Excellent |
| 6 workouts | 12 points | Outstanding |
| 7+ workouts | 14 points | Maximum |

### Maximum Points: 39 per Submission

- **Steps**: 10 points (≥10,000 steps)
- **Workouts**: 14 points (7+ workouts)
- **Sleep**: 15 points (≥9 hours)
- **Total**: 39 points maximum

## Example Calculations

### Example 1: Your Current Data (4 workouts)
- Steps: 9,279 → 0 points ✗
- Workouts: 4 → 8 points ✓
- Sleep: 9 hours → 15 points ✓
- **Total: 23 points**

### Example 2: Moderate Activity
- Steps: 12,000 → 10 points ✓
- Workouts: 3 → 6 points ✓
- Sleep: 7 hours → 0 points ✗
- **Total: 16 points**

### Example 3: High Activity
- Steps: 15,000 → 10 points ✓
- Workouts: 7 → 14 points ✓
- Sleep: 9 hours → 15 points ✓
- **Total: 39 points (Maximum!)**

### Example 4: Low Activity
- Steps: 8,000 → 0 points ✗
- Workouts: 1 → 2 points ✓
- Sleep: 6 hours → 0 points ✗
- **Total: 2 points**

## Why This Change?

### Before (Old System)
- 3 workouts = 75 points (too easy!)
- Maximum was 100 points
- Not challenging enough

### After (New System - Multiples of 2)
- 3 workouts = 6 points (balanced)
- Need 7+ workouts for maximum 14 points
- Points increase by 2 for each workout (2, 4, 6, 8, 10, 12, 14)
- Encourages consistent exercise

## How to Maximize Points

To earn the maximum 39 points per submission:

1. **Walk 10,000+ steps daily** → 10 points
2. **Complete 7+ workouts per week** → 14 points
3. **Sleep 9+ hours per night** → 15 points

## Discount Redemption

- **Cost**: 100 points
- **Benefit**: 20% insurance discount
- **With new system**: Need 3 submissions with maximum activity (39 points each) to redeem

## Technical Implementation

### Backend Calculation
```python
# Estimate workouts from heart rate
estimated_workouts = min(heart_rate // 20, 7)

# Workout points: multiples of 2
if estimated_workouts >= 7:
    points += 14  # Maximum
elif estimated_workouts >= 6:
    points += 12
elif estimated_workouts >= 5:
    points += 10
elif estimated_workouts >= 4:
    points += 8
elif estimated_workouts >= 3:
    points += 6
elif estimated_workouts >= 2:
    points += 4
elif estimated_workouts >= 1:
    points += 2
```

### Frontend Calculation
```javascript
// Convert workouts to heart rate for backend
const estimatedHeartRate = weeklyWorkouts * 20;
```

## Files Modified

1. `private-blockchain/app/api/fitness.py`
   - Updated `submit_fitness_data` endpoint
   - Updated `get_wellness_metrics` endpoint
   - Changed from flat 25 points per workout to tiered system

2. `healthchain-frontend/src/contexts/ContractsContext.jsx`
   - Updated comments to reflect new tiered system
   - Heart rate calculation remains the same (workouts × 20)

## Migration Notes

- Existing points in the database are preserved
- New submissions will use the tiered system
- Users will notice lower points per submission (more realistic)
- Encourages more consistent activity for maximum rewards
