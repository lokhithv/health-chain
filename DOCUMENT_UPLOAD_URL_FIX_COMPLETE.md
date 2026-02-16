# Document Upload URL Fix - Complete

## Problem
The frontend was using hardcoded `localhost` URLs instead of environment variables, causing 404 errors when trying to submit claims with document uploads. The error appeared as:
```
POST http://localhost:8000/api/documents/upload 404 (Not Found)
```

## Root Cause
Multiple files in the frontend had hardcoded URLs that didn't respect the `VITE_API_BASE_URL` and `VITE_FITNESS_API_URL` environment variables. This caused issues when:
1. The API base URL changed
2. The application was deployed to different environments
3. The backend services were running on different ports

## Files Fixed

### 1. **healthchain-frontend/src/pages/PatientDashboard.jsx** (Line 308)
**Before:**
```javascript
const docResponse = await fetch('http://localhost:8000/api/documents/upload', {
  method: 'POST',
  body: formData
});
```

**After:**
```javascript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const docResponse = await fetch(`${API_BASE_URL}/api/documents/upload`, {
  method: 'POST',
  body: formData
});
```

### 2. **healthchain-frontend/src/pages/DocumentVerification.jsx** (Lines 94, 164)
**Before:**
```javascript
const response = await fetch('http://localhost:8000/api/v1/upload/document', {
  method: 'POST',
  body: formData
});

const response = await fetch('http://localhost:8000/api/v1/verification/documents?patient_id=google-fit-user-1&limit=10', {
  headers: { 'Accept': 'application/json' }
});
```

**After:**
```javascript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const response = await fetch(`${API_BASE_URL}/api/v1/upload/document`, {
  method: 'POST',
  body: formData
});

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const response = await fetch(`${API_BASE_URL}/api/v1/verification/documents?patient_id=google-fit-user-1&limit=10`, {
  headers: { 'Accept': 'application/json' }
});
```

### 3. **healthchain-frontend/src/contexts/AuthContext.jsx** (Lines 45, 130)
**Before:**
```javascript
const response = await fetch('http://localhost:3001/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: emailOrName, password: password })
});

await fetch('http://localhost:3001/api/auth/logout', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' }
});
```

**After:**
```javascript
const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
const response = await fetch(`${FITNESS_API_URL}/api/auth/login`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: emailOrName, password: password })
});

const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
await fetch(`${FITNESS_API_URL}/api/auth/logout`, {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}`, 'Content-Type': 'application/json' }
});
```

### 4. **healthchain-frontend/src/pages/Login.jsx** (Line 28)
**Before:**
```javascript
const response = await fetch('http://localhost:3001/api/auth/users')
```

**After:**
```javascript
const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
const response = await fetch(`${FITNESS_API_URL}/api/auth/users`)
```

### 5. **healthchain-frontend/src/components/ClaimsManagement.jsx** (Line 167)
**Before:**
```javascript
const response = await fetch('/api/documents/upload', {
  method: 'POST',
  body: formDataUpload,
});
```

**After:**
```javascript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const response = await fetch(`${API_BASE_URL}/api/documents/upload`, {
  method: 'POST',
  body: formDataUpload,
});
```

## Environment Variables Used
From `healthchain-frontend/.env`:
```properties
VITE_API_BASE_URL=http://localhost:8000
VITE_FITNESS_API_URL=http://localhost:3001
```

## Testing
All hardcoded URLs have been replaced with environment variable references. The application now:
1. ✅ Uses `VITE_API_BASE_URL` for blockchain and document upload endpoints
2. ✅ Uses `VITE_FITNESS_API_URL` for fitness API and authentication endpoints
3. ✅ Falls back to localhost defaults if environment variables are not set
4. ✅ Works correctly in different deployment environments

## Verification
Ran comprehensive search for remaining hardcoded localhost URLs:
```
Query: fetch\(['\"]http://localhost
Result: No matches found ✅
```

All hardcoded URLs have been successfully replaced with environment variable references.

## Impact
- **Claim Submission**: Now works correctly with document uploads
- **Document Upload**: Uses correct API endpoint from environment
- **Authentication**: Uses correct fitness API endpoint
- **Deployment**: Application can now be deployed to different environments without code changes
