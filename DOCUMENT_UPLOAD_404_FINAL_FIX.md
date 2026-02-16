# Document Upload 404 Error - Final Fix

## Root Cause
The frontend was calling the wrong endpoint on the wrong service:
- **Wrong**: `http://localhost:8000/api/documents/upload` (blockchain service - doesn't exist)
- **Correct**: `http://localhost:8001/api/documents/document` (document verification service)

## Issues Found
1. PatientDashboard.jsx was calling `/api/documents/upload` on port 8000
2. ClaimsManagement.jsx was calling `/api/documents/upload` on port 8000  
3. DocumentUpload.jsx was missing required form fields
4. All components were missing required backend parameters

## Required Backend Parameters
The document verification service requires these form fields:
- `file` - The document file
- `claim_id` - The claim ID
- `document_type` - Type of document (e.g., 'medical_bill')
- `patient_id` - Patient identifier
- `patient_wallet` - Patient wallet address
- `consent_given` - Boolean consent flag
- `sender` - Sender wallet address

## Fixes Applied

### 1. PatientDashboard.jsx
```javascript
// Changed from:
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const docResponse = await fetch(`${API_BASE_URL}/api/documents/upload`, {

// To:
const DOC_SERVICE_URL = 'http://localhost:8001';
const docResponse = await fetch(`${DOC_SERVICE_URL}/api/documents/document`, {
```

Added all required form fields.

### 2. ClaimsManagement.jsx
```javascript
// Changed from:
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {

// To:
const DOC_SERVICE_URL = 'http://localhost:8001';
const response = await fetch(`${DOC_SERVICE_URL}/api/documents/document`, {
```

Added all required form fields.

### 3. DocumentUpload.jsx
- Already using correct proxy endpoint `/api/documents/document`
- Added missing required form fields

### 4. Vite Proxy Configuration
Already correctly configured in `vite.config.js`:
```javascript
proxy: {
  '/api/documents': {
    target: 'http://localhost:8001',  // Document service
    changeOrigin: true,
    secure: false,
  },
  '/api': {
    target: 'http://localhost:8000',  // Blockchain service
    changeOrigin: true,
    secure: false,
  },
}
```

### 5. Service Startup
Created `start-services.ps1` to start all services on correct ports:
- Private Blockchain: Port 8000
- Document Verification: Port 8001
- Fitness API: Port 3001
- Frontend: Port 5173

## Testing
1. Stop all running services
2. Run `.\start-services.ps1`
3. Wait for all services to start (check health endpoints)
4. Navigate to http://localhost:5173
5. Try uploading a document - should work without 404 errors

## Verification Commands
```powershell
# Check document service is running
Invoke-WebRequest -Uri http://localhost:8001/health -UseBasicParsing

# Check blockchain service is running
Invoke-WebRequest -Uri http://localhost:8000/health -UseBasicParsing

# Check API docs
# Document service: http://localhost:8001/docs
# Blockchain service: http://localhost:8000/docs
```

## Summary
The 404 error was caused by calling a non-existent endpoint on the wrong service. All frontend components now correctly call the document verification service on port 8001 with the proper endpoint `/api/documents/document` and all required parameters.
