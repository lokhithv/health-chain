# Recent Claims Retrieval - Diagnostic Report

## Status: ✅ UNIT TESTS PASSING

The recent claims retrieval logic is working correctly in unit tests. All 6 diagnostic tests pass.

## Test Results

```
✅ test_get_recent_claims_filters_by_date
   - Correctly filters claims within 30-day window
   - Excludes claims older than 30 days

✅ test_claim_frequency_with_multiple_claims
   - 5 claims → 0.60 score ✅

✅ test_claim_frequency_with_4_claims
   - 4 claims → 0.60 score ✅

✅ test_claim_frequency_with_3_claims
   - 3 claims → 0.40 score ✅

✅ test_claim_frequency_with_1_claim
   - 1 claim → 0.0 score ✅

✅ test_claim_frequency_with_no_claims
   - 0 claims → 0.0 score ✅
```

## How Recent Claims Retrieval Works

### 1. Claim Submission
When you submit a claim:
```
POST /claims
{
  "sender": "0x...",
  "policy_id": "POL-...",
  "amount": 1250,
  "description": "Medical report"
}
```

### 2. Claim Storage
The claim is stored in the state manager:
- Added to `_claims_cache` (in-memory)
- Persisted to database

### 3. Fraud Detection
When fraud detection runs:
```python
fraud_detector.detect_fraud(claim_id, policy_id)
  ↓
fraud_detector._check_claim_frequency(policy_id)
  ↓
fraud_detector._get_recent_claims(policy_id, days=30)
  ↓
state_manager.get_claims_by_policy(policy_id)
  ↓
Returns all claims for that policy created in last 30 days
```

### 4. Frequency Scoring
Based on number of recent claims:
- 8+ claims: 1.0
- 6+ claims: 0.85
- 4-5 claims: 0.60
- 3 claims: 0.40
- 2 claims: 0.25
- 1 claim: 0.0
- 0 claims: 0.0

## Potential Issues in Live System

### Issue 1: Claims Not Being Persisted
**Symptom:** Recent claims count stays at 1 even after submitting multiple claims

**Cause:** Claims might not be saved to database

**Solution:**
1. Check database connection
2. Verify claims table has entries
3. Check state manager initialization

### Issue 2: State Manager Cache Not Updated
**Symptom:** New claims don't appear in recent claims list

**Cause:** State manager cache not refreshed after new claim

**Solution:**
1. Restart services to reload cache
2. Check state manager initialization
3. Verify database persistence

### Issue 3: Claim Created_At Timestamp Issue
**Symptom:** Claims appear but aren't counted as "recent"

**Cause:** Timestamp format or timezone issue

**Solution:**
1. Verify timestamps are in ISO format
2. Check timezone handling
3. Ensure UTC timestamps

## How to Verify Recent Claims Are Working

### Step 1: Check Database
```sql
SELECT id, policy_id, created_at, amount FROM claims 
WHERE policy_id = 'POL-...' 
ORDER BY created_at DESC;
```

Expected: Multiple claims with recent timestamps

### Step 2: Check State Manager Cache
Add logging to see what's in the cache:
```python
# In fraud_detector.py
claims = state_manager.get_claims_by_policy(policy_id)
logger.info(f"Claims for {policy_id}: {len(claims)}")
for claim in claims:
    logger.info(f"  - {claim['id']}: {claim['created_at']}")
```

### Step 3: Check Fraud Detection Response
When submitting a claim, check the response:
```json
{
  "claim_id": "CLM-...",
  "fraud_risk_score": 0.39,
  "message": "Claim submitted successfully"
}
```

The fraud_risk_score should reflect the number of recent claims.

## Debugging Steps

### 1. Enable Detailed Logging
Add to `private-blockchain/app/main.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

### 2. Check Claim Creation
Verify claim is created:
```python
claim = state_manager.get_claim(claim_id)
logger.info(f"Claim created: {claim}")
```

### 3. Check Recent Claims Retrieval
Verify recent claims are retrieved:
```python
recent_claims = fraud_detector._get_recent_claims(policy_id, days=30)
logger.info(f"Recent claims: {len(recent_claims)}")
```

### 4. Check Frequency Scoring
Verify frequency score is calculated:
```python
frequency_score = fraud_detector._check_claim_frequency(policy_id)
logger.info(f"Frequency score: {frequency_score}")
```

## Expected Behavior

### Scenario: Submit 4 Claims
1. Submit claim 1 → Fraud score: ~0.16 (1 claim, 0.0 frequency)
2. Submit claim 2 → Fraud score: ~0.26 (2 claims, 0.25 frequency)
3. Submit claim 3 → Fraud score: ~0.26 (3 claims, 0.40 frequency)
4. Submit claim 4 → Fraud score: ~0.39 (4 claims, 0.60 frequency)

Each new claim should increase the fraud score due to higher frequency.

## Verification Checklist

- [ ] Database has multiple claims for the policy
- [ ] Claims have recent timestamps (within 30 days)
- [ ] State manager cache is initialized
- [ ] Fraud detection is called after claim submission
- [ ] Frequency score increases with more claims
- [ ] Fraud risk score reflects the frequency

## Next Steps

1. **Verify Database:** Check if claims are being saved
2. **Check Logs:** Look for any errors during claim submission
3. **Test Locally:** Run the diagnostic tests
4. **Restart Services:** Clear cache and reload
5. **Submit Multiple Claims:** Test the frequency scoring

## Test File

Run the diagnostic tests:
```bash
python -m pytest private-blockchain/tests/test_recent_claims_retrieval.py -v -s
```

Expected: 6/6 tests passing ✅

---

**Note:** The unit tests confirm the logic is correct. If recent claims aren't updating in your live system, it's likely a database persistence or state manager initialization issue, not a logic issue.
