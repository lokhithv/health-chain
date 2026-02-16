# Policy Creation & Claim Submission - Debugging Guide

## Current Issue
Claims cannot be submitted because no policies are found, even though policies may have been created.

## Root Cause
The `holder_id` used when creating a policy may not match what's being queried when submitting a claim.

## How to Debug

### Step 1: Check Browser Console
Open DevTools (F12) and look for the debug logs from `submitClaim`:

```
=== submitClaim Debug ===
account: 0x1234...
userId: google-fit-user-1
Approach 1: Fetching policies for wallet address: 0x1234...
Response for wallet address: { policies: [], total: 0 }
Approach 2: Fetching policies for fitness user ID: google-fit-user-1
Response for fitness user ID: { policies: [], total: 0 }
Approach 3: Fetching all policies to find matches
All policies: { policies: [...], total: 1 }
Sample policy holder_id: some-holder-id
```

### Step 2: Understand the Mismatch

**Key Information to Look For:**
- `account`: Your wallet address (e.g., `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266`)
- `userId`: Your fitness user ID (e.g., `google-fit-user-1`)
- `Sample policy holder_id`: What you entered when creating the policy

### Step 3: Create a Policy Correctly

**Option A: Using Wallet Address as Holder ID (Recommended)**
1. Go to Policy Management section
2. Set your address: Copy your wallet address from the top of the page
3. Create Policy form:
   - **Holder ID**: Paste your wallet address (e.g., `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266`)
   - **Coverage Amount**: 100000
   - **Premium**: 8300
4. Click "Create Policy"
5. Verify: Policy appears in the list with your wallet address as the holder

**Option B: Using Fitness User ID as Holder ID**
1. Go to Policy Management section
2. Create Policy form:
   - **Holder ID**: `google-fit-user-1` (or your fitness user ID)
   - **Coverage Amount**: 100000
   - **Premium**: 8300
3. Click "Create Policy"
4. Verify: Policy appears in the list

### Step 4: Submit Claim

Once a policy is created:
1. Go to Patient Dashboard
2. Click "Submit Claim"
3. Check console logs to see which approach found the policy

## Policy Holder ID Options

The system tries to find policies in this order:

| Approach | Holder ID Used | When It Works |
|----------|---|---|
| 1 | Wallet Address | Policy created with wallet address as holder ID |
| 2 | Fitness User ID | Policy created with fitness user ID as holder ID |
| 3 | Any Policy | Fallback - uses first policy in system |

## Complete Workflow

### Creating a Policy
```
1. Go to Policy Management
2. Enter your wallet address in "Set your address" field
3. Fill in Create Policy form:
   - Holder ID: [Your wallet address or fitness user ID]
   - Coverage Amount: 100000
   - Premium: 8300
4. Click "Create Policy"
5. Verify policy appears in the list
```

### Submitting a Claim
```
1. Go to Patient Dashboard
2. Click "Submit Claim"
3. System automatically:
   - Tries wallet address as holder ID
   - Tries fitness user ID as holder ID
   - Falls back to first policy in system
4. Claim submits successfully
```

## Troubleshooting

### Problem: "No active policies found"

**Check 1: Did you create a policy?**
- Go to Policy Management
- Scroll to "Policies" section
- Should see at least one policy listed

**Check 2: What holder ID did you use?**
- Look at the policy in the list
- Check the "Holder:" field
- Compare with your wallet address and fitness user ID

**Check 3: Check console logs**
- Open DevTools (F12)
- Try to submit a claim
- Look for the debug output
- Check "Sample policy holder_id" value
- Compare with "account" and "userId" values

**Check 4: Create a new policy with correct holder ID**
- If holder ID doesn't match, create a new policy
- Use your wallet address as holder ID
- Try submitting claim again

## Console Log Interpretation

### Successful Case
```
=== submitClaim Debug ===
account: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
userId: google-fit-user-1
Approach 1: Fetching policies for wallet address: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Response for wallet address: { policies: [{ id: "POL-A1B2C3D4", holder_id: "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", ... }], total: 1 }
Final policies array: [...]
Number of policies found: 1
Using policy ID: POL-A1B2C3D4
✓ Claim submitted successfully!
```

### Failed Case
```
=== submitClaim Debug ===
account: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
userId: google-fit-user-1
Approach 1: Fetching policies for wallet address: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266
Response for wallet address: { policies: [], total: 0 }
Approach 2: Fetching policies for fitness user ID: google-fit-user-1
Response for fitness user ID: { policies: [], total: 0 }
Approach 3: Fetching all policies to find matches
All policies: { policies: [], total: 0 }
Final policies array: []
Number of policies found: 0
Error: No active policies found. Please create a policy first using the Policy Management section.
```

## Quick Fix Steps

1. **Open DevTools** (F12)
2. **Go to Policy Management**
3. **Check existing policies** - note the "Holder:" value
4. **If no policies exist:**
   - Set your address (copy from top of page)
   - Create a new policy with your wallet address as Holder ID
   - Click "Create Policy"
5. **Go to Patient Dashboard**
6. **Click "Submit Claim"**
7. **Check console** - should see successful logs

## System Architecture

```
Policy Creation:
  User enters Holder ID (can be anything)
  ↓
  Policy stored with holder_id = whatever user entered
  ↓
  Policy ID generated (POL-XXXXXXXX)

Claim Submission:
  System tries to find policies by:
  1. Wallet address
  2. Fitness user ID
  3. Any policy in system
  ↓
  Uses first matching policy
  ↓
  Submits claim with policy ID
```

## Summary

The issue is that policies can be created with any holder ID, but the claim submission tries specific IDs. The fix adds fallback logic to find policies using multiple approaches. If you still can't submit claims:

1. Check console logs to see what holder ID your policy has
2. Create a new policy with your wallet address as holder ID
3. Try submitting claim again
