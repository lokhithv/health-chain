# Restart Services for Fraud Detection Demo

## Quick Start (All Services)

Open 4 separate PowerShell terminals and run these commands:

### Terminal 1: Blockchain Backend (Port 8000)
```powershell
cd private-blockchain
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2: Document Verification Service (Port 8001)
```powershell
cd document-verification-service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Terminal 3: Fitness API Service (Port 3001)
```powershell
cd fitness-api-service
npm start
```

### Terminal 4: Frontend (Port 5173)
```powershell
cd healthchain-frontend
npm run dev
```

---

## Verification Checklist

After starting all services, verify they're running:

### ✅ Blockchain Backend
- URL: http://localhost:8000
- Check: http://localhost:8000/docs (API docs)
- Expected: Swagger UI loads

### ✅ Document Verification Service
- URL: http://localhost:8001
- Check: http://localhost:8001/docs (API docs)
- Expected: Swagger UI loads

### ✅ Fitness API Service
- URL: http://localhost:3001
- Check: http://localhost:3001/health
- Expected: Health check response

### ✅ Frontend
- URL: http://localhost:5173
- Check: Page loads without errors
- Expected: Landing page displays

---

## What Changed

The fraud detection system has been optimized with new parameters:

### Claim Amount Scoring
- 60-75% of coverage: 0.65 (was 0.5)
- 75-100% of coverage: 0.75 (was 0.7)

### Claim Frequency Scoring
- 4+ claims: 0.60 (was 0.5)
- 3 claims: 0.40 (was 0.2)

### Document Verification Scoring
- Not verified: 0.75 (was 0.7)
- Pending: 0.55 (was 0.5)

### Pattern Detection Scoring
- 2 duplicates: 0.65 (was 0.6)
- 1 duplicate: 0.40 (was 0.3)

---

## Testing the New Parameters

### Step 1: Create a Policy
1. Go to http://localhost:5173
2. Login to your account
3. Create a policy with $2,000 coverage

### Step 2: Upload Medical Report
1. Go to Document Upload section
2. Upload your medical report PDF
3. Wait for verification to complete

### Step 3: Submit a Claim
1. Go to Claims Management
2. Create a new claim
3. Set amount to $1,250 (62.5% of coverage)
4. Submit the claim

### Step 4: Check Fraud Risk Score
1. View the claim details
2. Look for "fraud_risk_score" in the response
3. Expected: ~39-45% (0.39-0.45)

### Step 5: Show Your Mentor
1. Display the fraud risk score
2. Show the breakdown of factors
3. Explain how the system analyzed the PDF
4. Walk through the calculation

---

## Expected Fraud Risk Scores

### Scenario A: Moderate Risk
```
Claim: $1,250 (62.5% of $2,000)
Recent Claims: 4
Document: Pending
Expected Score: 39-45%
```

### Scenario B: Higher Risk
```
Claim: $1,600 (80% of $2,000)
Recent Claims: 5
Document: Not Verified
Expected Score: 45-55%
```

### Scenario C: Low Risk
```
Claim: $500 (25% of $2,000)
Recent Claims: 1
Document: Verified
Expected Score: 0-15%
```

---

## Troubleshooting

### Services Won't Start

**Blockchain Backend Error:**
```
Form data requires "python-multipart" to be installed
```
Solution:
```powershell
pip install python-multipart
```

**Port Already in Use:**
```
Address already in use
```
Solution:
```powershell
# Find and kill the process using the port
Get-Process | Where-Object {$_.Name -like "*python*"} | Stop-Process -Force
```

### Fraud Score is 0%

Check:
1. Claim has all required fields
2. Policy exists and has coverage_amount
3. Document verification status is set
4. Claim amount is valid

### PDF Not Parsing

Check:
1. File format is supported (PDF, PNG, JPEG)
2. File size is reasonable
3. Document verification service is running
4. Check logs for OCR errors

---

## Demo Flow

1. **Start all services** (4 terminals)
2. **Wait for all to be ready** (~30 seconds)
3. **Open frontend** at http://localhost:5173
4. **Login** with your account
5. **Create policy** with $2,000 coverage
6. **Upload PDF** (medical report)
7. **Submit claim** for $1,250
8. **Show fraud score** (~40%)
9. **Explain factors** to mentor
10. **Try different amounts** to show variation

---

## Performance Notes

- Blockchain backend: ~2-3 seconds to start
- Document verification: ~2-3 seconds to start
- Fitness API: ~1-2 seconds to start
- Frontend: ~3-5 seconds to start
- Total startup time: ~10-15 seconds

---

## Logs to Monitor

### Blockchain Backend
Look for:
```
INFO: Uvicorn running on http://0.0.0.0:8000
```

### Document Verification
Look for:
```
INFO: Uvicorn running on http://0.0.0.0:8001
```

### Fitness API
Look for:
```
Server running on port 3001
```

### Frontend
Look for:
```
VITE v... ready in ... ms
```

---

## After Demo

To stop all services:
1. Press `Ctrl+C` in each terminal
2. Wait for graceful shutdown
3. Close terminals

---

## Quick Reference

| Service | Port | Command | Status |
|---------|------|---------|--------|
| Blockchain | 8000 | `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000` | ✅ |
| Doc Verify | 8001 | `uvicorn app.main:app --reload --host 0.0.0.0 --port 8001` | ✅ |
| Fitness API | 3001 | `npm start` | ✅ |
| Frontend | 5173 | `npm run dev` | ✅ |

---

**Ready to Demo!** 🎉

All services are configured and ready to demonstrate the fraud detection system to your college mentor.
