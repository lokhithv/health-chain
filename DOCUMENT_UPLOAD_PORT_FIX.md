# Document Upload Port Configuration Fix

## Issue
The frontend was attempting to upload documents to `http://localhost:8001/api/documents/upload`, but the private-blockchain backend (which hosts the documents endpoint) runs on port 8000, not 8001.

## Root Cause
Port configuration mismatch:
- **Port 8000**: Private-blockchain backend (includes `/api/documents/upload` endpoint)
- **Port 3001**: Fitness API service
- **Port 8002**: Document verification service

The frontend was incorrectly configured to use port 8001, which doesn't host the documents endpoint.

## Fixes Applied

### 1. Frontend Code Fix
**File**: `healthchain-frontend/src/pages/PatientDashboard.jsx`

Changed:
```javascript
const docResponse = await fetch('http://localhost:8001/api/documents/upload', {
```

To:
```javascript
const docResponse = await fetch('http://localhost:8000/api/documents/upload', {
```

### 2. Frontend Environment Configuration
**File**: `healthchain-frontend/.env`

Updated:
```properties
# Before
VITE_DOC_VERIFICATION_URL=http://localhost:8001

# After
VITE_DOC_VERIFICATION_URL=http://localhost:8002
VITE_DOCUMENT_UPLOAD_URL=http://localhost:8000/api/documents/upload
```

## Service Port Mapping

| Service | Port | Endpoints |
|---------|------|-----------|
| Private Blockchain | 8000 | `/api/v1/*`, `/api/documents/*` |
| Fitness API | 3001 | `/api/fitness/*` |
| Document Verification | 8002 | `/api/verify/*` |

## Testing the Fix

1. Ensure private-blockchain is running on port 8000:
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

2. Frontend should now successfully upload documents to the correct endpoint

3. Expected behavior:
   - Document upload completes without 404 error
   - Backend validates claim_id and sender parameters
   - Document stored with metadata
   - Verification workflow triggered

## Notes on Redis Errors

The document verification service logs show Redis connection errors. This is expected and handled gracefully:
- Redis is optional for the verification service
- The service logs a warning but continues operating
- Document verification can proceed without Redis (no queue-based processing)
- To enable queue-based processing, start Redis: `redis-server`

## Verification

After applying these fixes:
1. Document upload endpoint is now accessible at: `http://localhost:8000/api/documents/upload`
2. All required Form parameters are sent: `file`, `claim_id`, `sender`
3. Backend documents router is registered in the FastAPI app
4. No more 404 errors on document upload
