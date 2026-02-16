# Claim Submission - "No Active Policies Found" Error Fix

## Error Message
```
Error submitting claim: Error: No active policies found. Please create a policy first.
at submitClaim (ContractsContext.jsx:200:15)
at async handleSubmitClaim (PatientDashboard.jsx:153:7)
```

## Root Cause Analysis

### The Problem
The frontend was querying for policies using the wrong ID:
- **Passed ID**: `fitnessUserId` (e.g., "google-fit-user-1") - used for fitness tracking
- **Expected ID**: `holder_id` (e.g., wallet address) - used for policy management

These are two different concepts in the system:
1. **Fitness User ID**: Identifies a user in the fitness tracking system
2. **Holder ID**: Identifies the policy holder (typically the wallet address)

### Data Flow Mismatch

```
❌ BEFORE (WRONG):
PatientDashboard.jsx
  ↓
  const fitnessUserId = getUserId(account)  // Returns "google-fit-user-1"
  ↓
  submitClaim(fitnessUserId, claimData)
  ↓
  ContractsContext.jsx
  ↓
  getPoliciesByHolder(fitnessUserId)  // Query with "google-fit-user-1"
  ↓
  Backend: SELECT * FROM policies WHERE holder_id = "google-fit-user-1"
  ↓
  Result: No policies found (because policies were created with holder_id = wallet address)
```

### How Policies Are Created

In `PolicyManagement.jsx`:
```javascript
const result = await createPolicy(
  userAddress,           // sender
  formData.holderID,     // holder_id (user enters this - typically wallet address)
  formData.coverage,
  formData.premium
);
```

The user creates a policy with `holderID` = their wallet address (or whatever they enter).

### The Fix

Use the wallet address (`account`) as the holder ID when querying for policies:

```javascript
✅ AFTER (CORRECT):
PatientDashboard.jsx
  ↓
  const fitnessUserId = getUserId(account)  // For fitness tracking
  ↓
  submitClaim(fitnessUserId, claimData)
  ↓
  ContractsContext.jsx
  ↓
  getPoliciesByHolder(account)  // Query with wallet address
  ↓
  Backend: SELECT * FROM policies WHERE holder_id = "0x1234..."
  ↓
  Result: Policies found! ✓
```

## Files Modified

### healthchain-frontend/src/contexts/ContractsContext.jsx
**Line 187-220: submitClaim function**

Changed from:
```javascript
const response = await blockchainService.getPoliciesByHolder(userId);
```

To:
```javascript
// Get user's policies using wallet address as holder ID
// Policies are created with holder_id = wallet address
const response = await blockchainService.getPoliciesByHolder(account);
```

## Key Insight

The `userId` parameter (fitnessUserId) is used for fitness tracking operations, but policies are managed separately with a holder ID. The holder ID should be the wallet address that created the policy.

## Testing the Fix

### Prerequisites
1. User must have a wallet connected
2. User must have created at least one policy with their wallet address as the holder ID

### Test Case 1: User with Policies
1. Create a policy (PolicyManagement component)
   - Enter your wallet address as "Holder ID"
   - Enter coverage and premium amounts
   - Click "Create Policy"
2. Go to PatientDashboard
3. Click "Submit Claim"
4. Expected: Claim submits successfully
5. Verify: Response includes `claim_id` and `fraud_risk_score`

### Test Case 2: User with No Policies
1. Go to PatientDashboard without creating a policy
2. Click "Submit Claim"
3. Expected: Error message "No active policies found. Please create a policy first."
4. User should create a policy first

### Test Case 3: Multiple Policies
1. Create multiple policies with the same wallet address
2. Click "Submit Claim"
3. Expected: Uses the first policy in the list
4. Verify: Claim is associated with correct policy

## System Architecture

### ID Types in HealthChain

| ID Type | Purpose | Example | Used In |
|---------|---------|---------|---------|
| **Wallet Address** | Identifies user on blockchain | `0x1234...` | Policy holder ID, sender address |
| **Fitness User ID** | Identifies user in fitness system | `google-fit-user-1` | Fitness data, wellness points |
| **Policy ID** | Identifies a specific policy | `POL-A1B2C3D4` | Claims, policy operations |
| **Claim ID** | Identifies a specific claim | `CLM-X1Y2Z3W4` | Claim tracking, fraud detection |

### When to Use Each ID

- **Wallet Address**: Policy creation, claim submission, blockchain transactions
- **Fitness User ID**: Fitness data submission, wellness points, discount redemption
- **Policy ID**: Claim submission (after fetching), policy activation/deactivation
- **Claim ID**: Claim approval, rejection, payment

## Summary

**Error**: "No active policies found"
**Cause**: Using fitness user ID instead of wallet address to query policies
**Fix**: Use `account` (wallet address) as holder ID when querying policies
**Status**: ✅ FIXED

The key is understanding that policies are tied to wallet addresses, not fitness user IDs. When submitting a claim, we need to find policies by the wallet address that created them.
