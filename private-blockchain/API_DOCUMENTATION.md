# HealthChain Private Blockchain - API Documentation

## Overview

The HealthChain Private Blockchain provides a comprehensive REST API for managing policies, claims, fitness data, and blockchain operations. The API is built with FastAPI and automatically generates interactive documentation.

## Quick Access

### Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

### Base URL

```
Development: http://localhost:8000/api/v1
Production: https://healthchain.example.com/api/v1
```

## Authentication

### API Key Authentication

All API requests require an API key header (if enabled):

```bash
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/v1/policies
```

### Transaction Signing

All transactions must be signed with the sender's ECDSA private key:

```python
from core.crypto import sign_transaction

# Sign transaction
signature = sign_transaction(transaction_data, private_key)

# Include in request
request = {
    "sender": "0x...",
    "action": "createPolicy",
    "data": {...},
    "signature": signature
}
```

## Response Format

### Success Response

```json
{
  "id": "0x...",
  "status": "success",
  "data": {...},
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Error Response

```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable error message",
  "details": "Additional context",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Common Error Codes

| Code | HTTP Status | Meaning |
|------|-------------|---------|
| INVALID_REQUEST | 400 | Request format is invalid |
| INVALID_SIGNATURE | 400 | Transaction signature verification failed |
| INVALID_NONCE | 400 | Transaction nonce is incorrect |
| UNAUTHORIZED | 401 | Missing or invalid API key |
| FORBIDDEN | 403 | User role does not permit action |
| NOT_FOUND | 404 | Resource not found |
| CONFLICT | 409 | Resource already exists or state conflict |
| RATE_LIMITED | 429 | Too many requests |
| INTERNAL_ERROR | 500 | Internal server error |

## API Endpoints

### Health & Status

#### Health Check

```
GET /health
```

Check API health status.

**Response**:
```json
{
  "status": "healthy",
  "service": "HealthChain Private Blockchain API",
  "version": "1.0.0",
  "blockchain_blocks": 42
}
```

### Transactions

#### Submit Transaction

```
POST /api/v1/transactions
```

Submit a new transaction to the blockchain.

**Request**:
```json
{
  "sender": "0x1234567890123456789012345678901234567890",
  "action": "createPolicy",
  "data": {
    "holder_id": "0x...",
    "coverage_amount": 100000,
    "premium": 500
  },
  "nonce": 1
}
```

**Response** (201 Created):
```json
{
  "id": "0x...",
  "sender": "0x...",
  "action": "createPolicy",
  "status": "PENDING",
  "timestamp": "2024-01-01T12:00:00Z",
  "nonce": 1
}
```

#### Get Transaction

```
GET /api/v1/transactions/{tx_id}
```

Get details of a specific transaction.

**Response**:
```json
{
  "id": "0x...",
  "sender": "0x...",
  "action": "createPolicy",
  "data": {...},
  "status": "CONFIRMED",
  "timestamp": "2024-01-01T12:00:00Z",
  "nonce": 1
}
```

#### List Transactions

```
GET /api/v1/transactions?skip=0&limit=100
```

List all transactions with pagination.

**Query Parameters**:
- `skip` (int): Number of transactions to skip (default: 0)
- `limit` (int): Maximum number of transactions to return (default: 100)

**Response**:
```json
{
  "transactions": [
    {
      "id": "0x...",
      "sender": "0x...",
      "action": "createPolicy",
      "status": "CONFIRMED",
      "timestamp": "2024-01-01T12:00:00Z",
      "nonce": 1
    }
  ],
  "total": 42
}
```

### Policies

#### Create Policy

```
POST /api/v1/policies
```

Create a new insurance policy.

**Request**:
```json
{
  "holder_id": "0x1234567890123456789012345678901234567890",
  "coverage_amount": 100000,
  "premium": 500
}
```

**Response** (201 Created):
```json
{
  "id": "0x...",
  "holder_id": "0x...",
  "coverage_amount": 100000,
  "premium": 500,
  "discount_percentage": 0,
  "status": "ACTIVE",
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### Get Policy

```
GET /api/v1/policies/{policy_id}
```

Get details of a specific policy.

**Response**:
```json
{
  "id": "0x...",
  "holder_id": "0x...",
  "coverage_amount": 100000,
  "premium": 500,
  "discount_percentage": 5,
  "status": "ACTIVE",
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### List Policies

```
GET /api/v1/policies?status=ACTIVE&holder_id=0x...&skip=0&limit=100
```

List all policies with optional filtering.

**Query Parameters**:
- `status` (string): Filter by status (ACTIVE, INACTIVE)
- `holder_id` (string): Filter by holder ID
- `skip` (int): Number of policies to skip (default: 0)
- `limit` (int): Maximum number of policies to return (default: 100)

**Response**:
```json
{
  "policies": [
    {
      "id": "0x...",
      "holder_id": "0x...",
      "coverage_amount": 100000,
      "premium": 500,
      "discount_percentage": 5,
      "status": "ACTIVE",
      "created_at": "2024-01-01T12:00:00Z",
      "updated_at": "2024-01-01T12:00:00Z"
    }
  ],
  "total": 10
}
```

#### Activate Policy

```
PUT /api/v1/policies/{policy_id}/activate
```

Activate an inactive policy.

**Response**:
```json
{
  "id": "0x...",
  "status": "ACTIVE",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### Deactivate Policy

```
PUT /api/v1/policies/{policy_id}/deactivate
```

Deactivate an active policy.

**Response**:
```json
{
  "id": "0x...",
  "status": "INACTIVE",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Claims

#### Submit Claim

```
POST /api/v1/claims
```

Submit a new insurance claim.

**Request**:
```json
{
  "policy_id": "0x...",
  "amount": 5000,
  "description": "Medical expenses"
}
```

**Response** (201 Created):
```json
{
  "id": "0x...",
  "policy_id": "0x...",
  "amount": 5000,
  "description": "Medical expenses",
  "status": "PENDING",
  "fraud_risk_score": 0.2,
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### Get Claim

```
GET /api/v1/claims/{claim_id}
```

Get details of a specific claim.

**Response**:
```json
{
  "id": "0x...",
  "policy_id": "0x...",
  "amount": 5000,
  "description": "Medical expenses",
  "status": "PENDING",
  "fraud_risk_score": 0.2,
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### List Claims

```
GET /api/v1/claims?status=PENDING&policy_id=0x...&skip=0&limit=100
```

List all claims with optional filtering.

**Query Parameters**:
- `status` (string): Filter by status (PENDING, APPROVED, REJECTED, PAID)
- `policy_id` (string): Filter by policy ID
- `skip` (int): Number of claims to skip (default: 0)
- `limit` (int): Maximum number of claims to return (default: 100)

**Response**:
```json
{
  "claims": [
    {
      "id": "0x...",
      "policy_id": "0x...",
      "amount": 5000,
      "status": "PENDING",
      "fraud_risk_score": 0.2,
      "created_at": "2024-01-01T12:00:00Z",
      "updated_at": "2024-01-01T12:00:00Z"
    }
  ],
  "total": 5
}
```

#### Approve Claim

```
PUT /api/v1/claims/{claim_id}/approve
```

Approve a pending claim (INSURER role required).

**Response**:
```json
{
  "id": "0x...",
  "status": "APPROVED",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### Reject Claim

```
PUT /api/v1/claims/{claim_id}/reject
```

Reject a pending claim (INSURER role required).

**Response**:
```json
{
  "id": "0x...",
  "status": "REJECTED",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

#### Pay Claim

```
PUT /api/v1/claims/{claim_id}/pay
```

Pay an approved claim (INSURER role required).

**Response**:
```json
{
  "id": "0x...",
  "status": "PAID",
  "paid_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Fitness Data

#### Submit Fitness Data

```
POST /api/v1/fitness
```

Submit fitness data for a user.

**Request**:
```json
{
  "user_id": "0x1234567890123456789012345678901234567890",
  "steps": 12000,
  "heart_rate": 72,
  "sleep_hours": 8.5
}
```

**Response** (201 Created):
```json
{
  "id": "0x...",
  "user_id": "0x...",
  "steps": 12000,
  "heart_rate": 72,
  "sleep_hours": 8.5,
  "timestamp": "2024-01-01T12:00:00Z",
  "discount_percentage": 10
}
```

#### Get Fitness Data

```
GET /api/v1/fitness/{user_id}?days=30&skip=0&limit=100
```

Get fitness data for a user.

**Query Parameters**:
- `days` (int): Number of days to retrieve (default: 30)
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum number of records to return (default: 100)

**Response**:
```json
{
  "user_id": "0x...",
  "fitness_data": [
    {
      "id": "0x...",
      "steps": 12000,
      "heart_rate": 72,
      "sleep_hours": 8.5,
      "timestamp": "2024-01-01T12:00:00Z"
    }
  ],
  "total": 30
}
```

#### Get Discount

```
GET /api/v1/fitness/{user_id}/discount
```

Get calculated premium discount for a user.

**Response**:
```json
{
  "user_id": "0x...",
  "discount_percentage": 10,
  "calculation_details": {
    "steps_score": 5,
    "heart_rate_score": 5,
    "sleep_score": 0,
    "total_score": 10
  },
  "last_updated": "2024-01-01T12:00:00Z"
}
```

### Blockchain

#### List Blocks

```
GET /api/v1/blockchain/blocks?skip=0&limit=100
```

List all blocks in the blockchain.

**Query Parameters**:
- `skip` (int): Number of blocks to skip (default: 0)
- `limit` (int): Maximum number of blocks to return (default: 100)

**Response**:
```json
{
  "blocks": [
    {
      "index": 0,
      "timestamp": "2024-01-01T12:00:00Z",
      "transactions_count": 1,
      "hash": "0x...",
      "previous_hash": "0x...",
      "merkle_root": "0x..."
    }
  ],
  "total": 42
}
```

#### Get Block

```
GET /api/v1/blockchain/blocks/{index}
```

Get details of a specific block.

**Response**:
```json
{
  "index": 0,
  "timestamp": "2024-01-01T12:00:00Z",
  "transactions": [
    {
      "id": "0x...",
      "sender": "0x...",
      "action": "createPolicy",
      "data": {...}
    }
  ],
  "hash": "0x...",
  "previous_hash": "0x...",
  "merkle_root": "0x...",
  "validator": "0x...",
  "validator_signature": "0x..."
}
```

#### Get State

```
GET /api/v1/blockchain/state
```

Get current blockchain state.

**Response**:
```json
{
  "policies_count": 100,
  "claims_count": 50,
  "fitness_data_count": 1000,
  "total_transactions": 1150,
  "total_blocks": 42,
  "last_block_timestamp": "2024-01-01T12:00:00Z"
}
```

## Request Examples

### Using cURL

```bash
# Health check
curl http://localhost:8000/health

# Submit transaction
curl -X POST http://localhost:8000/api/v1/transactions \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{
    "sender": "0x...",
    "action": "createPolicy",
    "data": {...},
    "nonce": 1
  }'

# Get policy
curl http://localhost:8000/api/v1/policies/0x... \
  -H "X-API-Key: your-api-key"

# List claims
curl "http://localhost:8000/api/v1/claims?status=PENDING" \
  -H "X-API-Key: your-api-key"
```

### Using Python

```python
import requests

# Health check
response = requests.get('http://localhost:8000/health')
print(response.json())

# Submit transaction
headers = {'X-API-Key': 'your-api-key'}
data = {
    'sender': '0x...',
    'action': 'createPolicy',
    'data': {...},
    'nonce': 1
}
response = requests.post(
    'http://localhost:8000/api/v1/transactions',
    json=data,
    headers=headers
)
print(response.json())

# Get policy
response = requests.get(
    'http://localhost:8000/api/v1/policies/0x...',
    headers=headers
)
print(response.json())
```

### Using JavaScript

```javascript
// Health check
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(data => console.log(data));

// Submit transaction
const headers = {
  'Content-Type': 'application/json',
  'X-API-Key': 'your-api-key'
};

const data = {
  sender: '0x...',
  action: 'createPolicy',
  data: {...},
  nonce: 1
};

fetch('http://localhost:8000/api/v1/transactions', {
  method: 'POST',
  headers: headers,
  body: JSON.stringify(data)
})
  .then(r => r.json())
  .then(data => console.log(data));
```

## Rate Limiting

When rate limiting is enabled, responses include rate limit headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1609502400
```

If rate limit is exceeded, the API returns:

```
HTTP 429 Too Many Requests
```

## Pagination

List endpoints support pagination with `skip` and `limit` parameters:

```
GET /api/v1/policies?skip=0&limit=50
```

Response includes total count:

```json
{
  "policies": [...],
  "total": 150
}
```

## Filtering

List endpoints support filtering with query parameters:

```
GET /api/v1/claims?status=PENDING&policy_id=0x...
```

## Sorting

List endpoints support sorting with `sort_by` and `sort_order` parameters:

```
GET /api/v1/policies?sort_by=created_at&sort_order=desc
```

## Webhooks

Webhooks can be configured to receive notifications for events:

```
POST /api/v1/webhooks
```

**Request**:
```json
{
  "url": "https://example.com/webhook",
  "events": ["policy.created", "claim.approved", "claim.paid"]
}
```

## API Versioning

The API uses URL versioning:

- Current version: `/api/v1`
- Future versions: `/api/v2`, `/api/v3`, etc.

## Related Documentation

- [Configuration Guide](CONFIGURATION_GUIDE.md) - Configuration options
- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Deployment procedures
- [Troubleshooting Guide](TROUBLESHOOTING_GUIDE.md) - Common issues and solutions
- [Architecture Documentation](ARCHITECTURE.md) - System design
- [Quick Start Guide](QUICK_START.md) - Quick setup instructions

## Support

For API support and issues:

1. Check the [Troubleshooting Guide](TROUBLESHOOTING_GUIDE.md)
2. Review the [Configuration Guide](CONFIGURATION_GUIDE.md)
3. Check the interactive documentation at `/docs`
4. Review logs for error details

## Changelog

### Version 1.0.0 (2024-01-01)

- Initial release
- Transaction endpoints
- Policy endpoints
- Claim endpoints
- Fitness endpoints
- Blockchain endpoints
- Health check endpoint
