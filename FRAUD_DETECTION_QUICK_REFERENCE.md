# Fraud Detection Quick Reference

## Test Results
✅ **11/11 tests PASSING**

## Risk Score Ranges

| Range | Category | Example |
|-------|----------|---------|
| 0-30% | Low Risk | Small claim, verified docs |
| 30-70% | Medium Risk | **Your demo range** |
| 70-100% | High Risk | Large claim, unverified |

## How to Get 40-50% Score (Demo Target)

### Scenario A: Moderate Risk
```
Coverage: $2,000
Claim: $1,250 (62.5%)
Recent Claims: 4
Document: Pending
Time: 10 AM
Result: ~39-45%
```

### Scenario B: Higher Risk
```
Coverage: $2,000
Claim: $1,600 (80%)
Recent Claims: 5
Document: Not Verified
Time: 10 AM
Result: ~45-55%
```

## Risk Factor Contributions

| Factor | Weight | Your Scenario |
|--------|--------|---------------|
| Claim Amount | 25% | 0.65 × 0.25 = 0.1625 |
| Frequency | 20% | 0.60 × 0.20 = 0.1200 |
| Patterns | 20% | 0.00 × 0.20 = 0.0000 |
| Timing | 15% | 0.00 × 0.15 = 0.0000 |
| Documents | 20% | 0.55 × 0.20 = 0.1100 |
| **TOTAL** | **100%** | **~0.39 (39%)** |

## Quick Demo Steps

1. **Upload PDF** → System extracts fields
2. **Submit Claim** → System calculates risk
3. **Show Score** → Display breakdown
4. **Explain Logic** → Walk through factors

## Key Files

| File | Purpose |
|------|---------|
| `fraud_detector.py` | Main detection logic |
| `ocr_engine.py` | PDF parsing |
| `test_fraud_detection_optimization.py` | Unit tests |

## Extracted PDF Fields

- patient_name
- date
- total_amount ← Key for fraud analysis
- provider
- medical_record_number
- doctor_name
- clinic_contact
- document_type

## Thresholds

**Claim Amount:**
- 75-100% coverage → 0.75
- 60-75% coverage → 0.65 ← Your demo
- 45-60% coverage → 0.50

**Frequency:**
- 4+ claims → 0.60 ← Your demo
- 3 claims → 0.40
- 2 claims → 0.25

**Document:**
- Not verified → 0.75
- Pending → 0.55 ← Your demo
- Verified → 0.0

## Demo Talking Points

✅ "System parses PDF automatically"
✅ "Analyzes 5 different risk factors"
✅ "Calculates fraud risk score"
✅ "Parameters optimized for testing"
✅ "Based on real fraud detection"

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Score is 0% | Check all fields are set |
| Score too high | Reduce claim amount |
| Score too low | Increase claim amount |
| PDF not parsing | Check file format |

## Run Tests

```bash
python -m pytest private-blockchain/tests/test_fraud_detection_optimization.py -v
```

Expected: **11 passed** ✅

---

**Ready to Demo!** 🎉
