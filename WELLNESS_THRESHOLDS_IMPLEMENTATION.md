# Wellness Points & Insurance Claims Thresholds

## Overview
Implemented smart contract-aligned threshold values for wellness points calculation and insurance claim processing in the HealthChain frontend.

## Wellness Points Thresholds

### Points Awarded Per Activity
- **POINTS_PER_10K_STEPS**: 10 points per 10,000 steps
  - Example: 15,000 steps = 10 points, 20,000 steps = 20 points
  
- **POINTS_PER_WORKOUT**: 25 points per workout session
  - Example: 3 workouts = 75 points
  
- **POINTS_PER_GOOD_SLEEP**: 15 points for healthy sleep (≥7 hours)
  - Awarded only if sleep hours ≥ 7 hours

### Discount Redemption Thresholds
- **PREMIUM_DISCOUNT_COST**: 100 points required to redeem a discount
  - Users must accumulate 100 wellness points before they can redeem
  
- **MAX_DISCOUNT_PERCENTAGE**: 20% maximum discount on insurance premiums
  - Discount can range from 0-20% based on fitness metrics
  
- **DISCOUNT_VALIDITY_DAYS**: 30 days
  - Redeemed discounts are valid for 30 days

## Fitness Metrics Thresholds

### Steps-Based Discount Tiers
- **STEPS_TIER_1**: 10,000 steps = 5% discount
- **STEPS_TIER_2**: 15,000 steps = 10% discount

### Heart Rate Thresholds
- **HEALTHY_HEART_RATE_MIN**: 60 bpm
- **HEALTHY_HEART_RATE_MAX**: 100 bpm
- Healthy heart rate = 5% discount

### Sleep Thresholds
- **HEALTHY_SLEEP_HOURS**: 7 hours minimum
- Healthy sleep (≥7 hours) = 5% discount

## Implementation Details

### Wellness Points Calculation
The dashboard now calculates wellness points dynamically based on current fitness data:

```javascript
const calculateWellnessPoints = (fitness) => {
  let points = 0;
  
  // Steps: 10 points per 10k steps
  points += Math.floor(fitness.steps / 10000) * 10;
  
  // Workouts: 25 points per workout
  points += fitness.workouts * 25;
  
  // Sleep: 15 points if >= 7 hours
  if (fitness.sleepHours >= 7) {
    points += 15;
  }
  
  return points;
};
```

### Example Scenarios

**Scenario 1: Moderate Activity**
- Steps: 12,000 (1 × 10 = 10 points)
- Workouts: 2 (2 × 25 = 50 points)
- Sleep: 6 hours (0 points - below threshold)
- **Total: 60 points** (cannot redeem yet, needs 100)

**Scenario 2: High Activity**
- Steps: 18,000 (1 × 10 = 10 points)
- Workouts: 4 (4 × 25 = 100 points)
- Sleep: 8 hours (15 points - meets threshold)
- **Total: 125 points** (can redeem 100 points for discount)

**Scenario 3: Maximum Activity**
- Steps: 20,000 (2 × 10 = 20 points)
- Workouts: 7 (7 × 25 = 175 points)
- Sleep: 9 hours (15 points)
- **Total: 210 points** (can redeem multiple discounts)

## Insurance Claim Integration

### Discount Application to Claims
When users submit insurance claims:
1. Active discounts are checked
2. If discount is valid and not expired, it's applied to the claim
3. Discount reduces the final claim amount
4. Maximum discount applied: 20% of claim amount

### Claim Submission Requirements
- User must have active wallet connection
- Claim amount must be positive
- Claim description is required
- Optional: Apply active discount to reduce claim amount

## Files Modified
1. **healthchain-frontend/src/contexts/ContractsContext.jsx**
   - Added WELLNESS_THRESHOLDS constant
   - Exported thresholds in context value

2. **healthchain-frontend/src/pages/PatientDashboard.jsx**
   - Added calculateWellnessPoints function
   - Updated wellness data calculation based on fitness metrics
   - Updated redeem discount button to use PREMIUM_DISCOUNT_COST threshold
   - Updated button description to show dynamic threshold values

## Smart Contract Alignment
All thresholds are aligned with the WellnessRewards smart contract constants:
- POINTS_PER_10K_STEPS
- POINTS_PER_WORKOUT
- POINTS_PER_GOOD_SLEEP
- PREMIUM_DISCOUNT_COST
- MAX_DISCOUNT_PERCENTAGE
- DISCOUNT_VALIDITY_DAYS

These values ensure consistency between frontend UI and blockchain contract logic.
