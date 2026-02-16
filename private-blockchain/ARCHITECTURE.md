# HealthChain Private Blockchain - Architecture Documentation

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Layers](#architecture-layers)
3. [Component Details](#component-details)
4. [Data Flow](#data-flow)
5. [Database Schema](#database-schema)
6. [API Endpoint Structure](#api-endpoint-structure)
7. [Security Architecture](#security-architecture)
8. [Deployment Architecture](#deployment-architecture)
9. [Scalability Considerations](#scalability-considerations)
10. [Performance Characteristics](#performance-characteristics)

## System Overview

The HealthChain Private Blockchain is a Python-based implementation that provides a self-contained blockchain system for health insurance operations. It replaces Quorum smart contract logic with a lightweight private blockchain using Proof-of-Authority consensus.

### Key Features

- **Proof-of-Authority Consensus**: Designated validators approve new blocks
- **ECDSA Cryptography**: Transaction signing and verification using secp256k1 curve
- **State Management**: Persistent state with in-memory caching
- **Role-Based Access Control**: ADMIN, INSURER, ORACLE, HOLDER roles
- **Audit Trail**: Immutable record of all state changes
- **REST API**: FastAPI-based HTTP interface
- **Service Integration**: Connects with fitness-api-service and document-verification-service

### System Boundaries

```
┌─────────────────────────────────────────────────────────────┐
│                    External Systems                         │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Fitness API      │  │ Document         │                │
│  │ Service          │  │ Verification     │                │
│  └──────────────────┘  └──────────────────┘                │
└─────────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│         HealthChain Private Blockchain System               │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              REST API Layer (FastAPI)               │   │
│  │  /transactions, /policies, /claims, /fitness, etc   │   │
│  └─────────────────────────────────────────────────────┘   │
│                         ↓                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           Business Logic Layer                      │   │
│  │  Policy, Claim, Fitness, Discount, Fraud, Audit    │   │
│  └─────────────────────────────────────────────────────┘   │
│                         ↓                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         Blockchain Core Layer                       │   │
│  │  Blockchain, Consensus, State, Transaction, Crypto │   │
│  └─────────────────────────────────────────────────────┘   │
│                         ↓                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │         Persistence Layer                           │   │
│  │  SQLAlchemy ORM, SQLite/PostgreSQL                  │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Application                     │
│              (React/Vue.js Web Interface)                   │
└─────────────────────────────────────────────────────────────┘
```

## Architecture Layers

### 1. REST API Layer

**Purpose**: HTTP interface for external clients

**Components**:
- `app/main.py` - FastAPI application setup
- `app/api/transactions.py` - Transaction endpoints
- `app/api/policies.py` - Policy endpoints
- `app/api/claims.py` - Claim endpoints
- `app/api/fitness.py` - Fitness endpoints
- `app/api/blockchain.py` - Blockchain endpoints

**Responsibilities**:
- Accept HTTP requests
- Validate request formats
- Route to business logic
- Return JSON responses
- Handle errors and exceptions

**Key Endpoints**:
```
POST   /api/v1/transactions          - Submit transaction
GET    /api/v1/transactions/{id}     - Get transaction
GET    /api/v1/policies              - List policies
POST   /api/v1/policies              - Create policy
GET    /api/v1/claims                - List claims
POST   /api/v1/claims                - Submit claim
GET    /api/v1/fitness/{user_id}     - Get fitness data
GET    /api/v1/blockchain/blocks     - List blocks
GET    /api/v1/blockchain/state      - Get state
GET    /health                       - Health check
```

### 2. Business Logic Layer

**Purpose**: Implement domain-specific business rules

**Components**:
- `services/policy_manager.py` - Policy operations
- `services/claim_manager.py` - Claim operations
- `services/fitness_tracker.py` - Fitness data tracking
- `services/discount_calculator.py` - Premium discount calculation
- `services/fraud_detector.py` - Fraud detection
- `services/audit_logger.py` - Audit trail management
- `services/user_manager.py` - User and role management

**Responsibilities**:
- Validate business rules
- Execute transactions
- Calculate metrics
- Detect fraud
- Maintain audit trail

**Example: Policy Creation Flow**:
```
1. API receives POST /policies request
2. PolicyManager.create_policy() validates request
3. Creates Transaction object
4. Signs transaction with sender's private key
5. Adds to transaction pool
6. Blockchain creates block with transaction
7. StateManager persists policy to database
8. AuditLogger records creation
9. Returns policy ID to client
```

### 3. Blockchain Core Layer

**Purpose**: Implement blockchain functionality

**Components**:
- `core/blockchain.py` - Blockchain chain management
- `core/block.py` - Block structure and operations
- `core/transaction.py` - Transaction structure and operations
- `core/consensus.py` - Proof-of-Authority consensus
- `core/state_manager.py` - State persistence and recovery
- `core/crypto.py` - ECDSA cryptography
- `core/access_control.py` - Role-based access control

**Responsibilities**:
- Manage chain of blocks
- Validate blocks and transactions
- Implement consensus mechanism
- Manage state persistence
- Provide cryptographic operations
- Enforce access control

**Key Algorithms**:
- Merkle tree calculation for transaction verification
- ECDSA signing and verification
- Proof-of-Authority consensus validation
- Nonce-based replay attack prevention

### 4. Persistence Layer

**Purpose**: Store and retrieve data

**Components**:
- `database/db.py` - Database connection and session management
- `database/models.py` - SQLAlchemy ORM models
- `app/config.py` - Configuration management

**Responsibilities**:
- Manage database connections
- Define data models
- Handle transactions
- Provide query interface

**Supported Databases**:
- SQLite (development)
- PostgreSQL (production)

## Component Details

### Blockchain Component

**File**: `core/blockchain.py`

**Responsibilities**:
- Maintain chain of blocks
- Validate new blocks
- Add blocks to chain
- Retrieve blocks and state
- Manage genesis block

**Key Methods**:
```python
class Blockchain:
    def __init__(validator_address, validator_private_key)
    def create_block(transactions) -> Block
    def add_block(block) -> bool
    def validate_chain() -> bool
    def get_block(index) -> Block
    def get_state() -> Dict
```

**State Management**:
- In-memory chain of blocks
- In-memory state cache
- Database persistence
- Recovery on startup

### Consensus Component

**File**: `core/consensus.py`

**Responsibilities**:
- Validate block proposer
- Verify block signature
- Validate transactions in block
- Accept/reject blocks

**Proof-of-Authority Algorithm**:
```
1. Verify proposer is authorized validator
2. Verify block signature with validator's public key
3. For each transaction in block:
   a. Verify transaction signature
   b. Verify transaction nonce
   c. Verify sender has required role
   d. Verify transaction data is valid
4. If all checks pass, accept block
5. Update state with transaction effects
```

### State Manager Component

**File**: `core/state_manager.py`

**Responsibilities**:
- Maintain current state
- Persist state to database
- Recover state on startup
- Provide state queries
- Ensure atomic updates

**State Entities**:
- Policies (ID, holder, coverage, premium, status)
- Claims (ID, policy, amount, status, fraud score)
- Fitness data (user, steps, heart rate, sleep)
- Audit logs (timestamp, actor, action, entity, changes)

**State Persistence Flow**:
```
Transaction Executed
    ↓
In-Memory State Updated
    ↓
Database Transaction Started
    ↓
State Changes Persisted
    ↓
Audit Log Created
    ↓
Database Transaction Committed
    ↓
Confirmation Returned
```

### Cryptography Component

**File**: `core/crypto.py`

**Responsibilities**:
- Generate ECDSA key pairs
- Sign transactions and blocks
- Verify signatures
- Hash data

**Cryptographic Details**:
- **Algorithm**: ECDSA (Elliptic Curve Digital Signature Algorithm)
- **Curve**: secp256k1 (same as Ethereum)
- **Hash Function**: SHA-256
- **Key Format**: PEM-encoded

**Signing Process**:
```
1. Serialize transaction data (excluding signature)
2. Hash with SHA-256
3. Sign hash with ECDSA private key
4. Encode signature as hex string
5. Attach to transaction
```

### Access Control Component

**File**: `core/access_control.py`

**Responsibilities**:
- Define roles and permissions
- Check access for operations
- Enforce role-based restrictions

**Roles and Permissions**:
```
ADMIN:
  - All operations

INSURER:
  - Create policies
  - Approve/reject/pay claims
  - View policies and claims

ORACLE:
  - Submit fitness data
  - View fitness data

HOLDER:
  - View own policies and claims
  - Submit claims
```

## Data Flow

### Transaction Submission Flow

```
Client
  ↓
POST /api/v1/transactions
  ↓
API validates request format
  ↓
Access control checks sender role
  ↓
Transaction created and signed
  ↓
Added to transaction pool
  ↓
Block creation triggered (if pool full or timeout)
  ↓
Consensus validates block
  ↓
State updated with transaction effects
  ↓
State persisted to database
  ↓
Audit log created
  ↓
Response returned to client
```

### Policy Creation Flow

```
Client submits: POST /policies
  ↓
PolicyManager.create_policy()
  ↓
Validate policy data
  ↓
Create Transaction(action="createPolicy", data={...})
  ↓
Sign transaction with sender's private key
  ↓
Submit to blockchain
  ↓
Blockchain adds to transaction pool
  ↓
Block created with transaction
  ↓
Consensus validates block
  ↓
StateManager.apply_transaction()
  ↓
Policy stored in database
  ↓
AuditLogger.log_policy_creation()
  ↓
Return policy ID to client
```

### Claim Processing Flow

```
Client submits: POST /claims
  ↓
ClaimManager.submit_claim()
  ↓
Validate claim data
  ↓
FraudDetector.detect_fraud()
  ↓
Calculate fraud risk score
  ↓
Create Transaction(action="submitClaim", data={...})
  ↓
Sign and submit to blockchain
  ↓
Block created and validated
  ↓
StateManager applies transaction
  ↓
Claim stored with fraud score
  ↓
AuditLogger records submission
  ↓
Return claim ID to client
```

### Fitness Data and Discount Flow

```
Client submits: POST /fitness
  ↓
FitnessTracker.update_fitness_data()
  ↓
Validate fitness data
  ↓
Create Transaction(action="updateFitnessData", data={...})
  ↓
Sign and submit to blockchain
  ↓
Block created and validated
  ↓
StateManager applies transaction
  ↓
DiscountCalculator.calculate_discount()
  ↓
Evaluate fitness metrics
  ↓
Calculate discount percentage (0-20%)
  ↓
Update policy premium
  ↓
Persist changes to database
  ↓
AuditLogger records changes
  ↓
Return updated discount to client
```

## Database Schema

### Blocks Table

```sql
CREATE TABLE blocks (
    id SERIAL PRIMARY KEY,
    index INTEGER UNIQUE NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    previous_hash VARCHAR(64) NOT NULL,
    merkle_root VARCHAR(64) NOT NULL,
    validator VARCHAR(40) NOT NULL,
    validator_signature TEXT NOT NULL,
    nonce INTEGER NOT NULL,
    hash VARCHAR(64) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_blocks_index ON blocks(index);
CREATE INDEX idx_blocks_hash ON blocks(hash);
```

### Transactions Table

```sql
CREATE TABLE transactions (
    id VARCHAR(66) PRIMARY KEY,
    block_id INTEGER REFERENCES blocks(id),
    timestamp TIMESTAMP NOT NULL,
    sender VARCHAR(40) NOT NULL,
    nonce INTEGER NOT NULL,
    action VARCHAR(50) NOT NULL,
    data JSONB NOT NULL,
    signature TEXT NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_transactions_sender ON transactions(sender);
CREATE INDEX idx_transactions_action ON transactions(action);
CREATE INDEX idx_transactions_status ON transactions(status);
```

### Policies Table

```sql
CREATE TABLE policies (
    id VARCHAR(66) PRIMARY KEY,
    holder_id VARCHAR(40) NOT NULL,
    coverage_amount DECIMAL(18, 2) NOT NULL,
    premium DECIMAL(18, 2) NOT NULL,
    discount_percentage FLOAT DEFAULT 0,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_policies_holder ON policies(holder_id);
CREATE INDEX idx_policies_status ON policies(status);
```

### Claims Table

```sql
CREATE TABLE claims (
    id VARCHAR(66) PRIMARY KEY,
    policy_id VARCHAR(66) NOT NULL REFERENCES policies(id),
    amount DECIMAL(18, 2) NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(20) NOT NULL,
    fraud_risk_score FLOAT DEFAULT 0,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    paid_at TIMESTAMP
);

CREATE INDEX idx_claims_policy ON claims(policy_id);
CREATE INDEX idx_claims_status ON claims(status);
CREATE INDEX idx_claims_fraud_score ON claims(fraud_risk_score);
```

### Fitness Data Table

```sql
CREATE TABLE fitness_data (
    id VARCHAR(66) PRIMARY KEY,
    user_id VARCHAR(40) NOT NULL,
    steps INTEGER NOT NULL,
    heart_rate INTEGER NOT NULL,
    sleep_hours FLOAT NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_fitness_user ON fitness_data(user_id);
CREATE INDEX idx_fitness_timestamp ON fitness_data(timestamp);
```

### Audit Logs Table

```sql
CREATE TABLE audit_logs (
    id VARCHAR(66) PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    actor VARCHAR(40) NOT NULL,
    action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(66) NOT NULL,
    old_value JSONB,
    new_value JSONB,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_actor ON audit_logs(actor);
```

## API Endpoint Structure

### RESTful Design

All endpoints follow RESTful conventions:

```
GET    /api/v1/{resource}           - List resources
POST   /api/v1/{resource}           - Create resource
GET    /api/v1/{resource}/{id}      - Get resource
PUT    /api/v1/{resource}/{id}      - Update resource
DELETE /api/v1/{resource}/{id}      - Delete resource
```

### Transaction Endpoints

```
POST   /api/v1/transactions
       Submit a new transaction
       Request: { action, data, sender, nonce }
       Response: { id, status, timestamp }

GET    /api/v1/transactions
       List all transactions
       Query params: ?status=PENDING&limit=100
       Response: [{ id, action, status, timestamp }]

GET    /api/v1/transactions/{id}
       Get transaction details
       Response: { id, action, data, signature, status }
```

### Policy Endpoints

```
POST   /api/v1/policies
       Create new policy
       Request: { holder_id, coverage_amount, premium }
       Response: { id, status, created_at }

GET    /api/v1/policies
       List all policies
       Query params: ?status=ACTIVE&holder_id=0x...
       Response: [{ id, holder_id, premium, status }]

GET    /api/v1/policies/{id}
       Get policy details
       Response: { id, holder_id, coverage_amount, premium, discount_percentage, status }

PUT    /api/v1/policies/{id}/activate
       Activate policy
       Response: { id, status, updated_at }

PUT    /api/v1/policies/{id}/deactivate
       Deactivate policy
       Response: { id, status, updated_at }
```

### Claim Endpoints

```
POST   /api/v1/claims
       Submit new claim
       Request: { policy_id, amount, description }
       Response: { id, status, fraud_risk_score }

GET    /api/v1/claims
       List all claims
       Query params: ?status=PENDING&policy_id=0x...
       Response: [{ id, policy_id, amount, status }]

GET    /api/v1/claims/{id}
       Get claim details
       Response: { id, policy_id, amount, status, fraud_risk_score }

PUT    /api/v1/claims/{id}/approve
       Approve claim
       Response: { id, status, updated_at }

PUT    /api/v1/claims/{id}/reject
       Reject claim
       Response: { id, status, updated_at }

PUT    /api/v1/claims/{id}/pay
       Pay claim
       Response: { id, status, paid_at }
```

### Fitness Endpoints

```
POST   /api/v1/fitness
       Submit fitness data
       Request: { user_id, steps, heart_rate, sleep_hours }
       Response: { id, discount_percentage }

GET    /api/v1/fitness/{user_id}
       Get fitness data for user
       Query params: ?days=30
       Response: [{ id, steps, heart_rate, sleep_hours, timestamp }]

GET    /api/v1/fitness/{user_id}/discount
       Get calculated discount for user
       Response: { user_id, discount_percentage, calculation_details }
```

### Blockchain Endpoints

```
GET    /api/v1/blockchain/blocks
       List all blocks
       Query params: ?limit=100&offset=0
       Response: [{ index, timestamp, transactions_count, hash }]

GET    /api/v1/blockchain/blocks/{index}
       Get specific block
       Response: { index, timestamp, transactions, merkle_root, validator_signature }

GET    /api/v1/blockchain/state
       Get current blockchain state
       Response: { policies_count, claims_count, fitness_data_count, total_transactions }

GET    /health
       Health check
       Response: { status, service, version, blockchain_blocks }
```

## Security Architecture

### Authentication

**API Key Authentication**:
- Clients include `X-API-Key` header
- Server validates against configured API keys
- Enabled via `API_KEY_ENABLED` configuration

**Transaction Signing**:
- All transactions signed with sender's ECDSA private key
- Server verifies signature before accepting transaction
- Prevents unauthorized transaction submission

### Authorization

**Role-Based Access Control**:
- Each user has a role (ADMIN, INSURER, ORACLE, HOLDER)
- Each action requires specific role
- Access control enforced at API and blockchain layers

**Permission Matrix**:
```
Action                  ADMIN  INSURER  ORACLE  HOLDER
createPolicy            ✓      ✓        ✗       ✗
activatePolicy          ✓      ✓        ✗       ✗
deactivatePolicy        ✓      ✓        ✗       ✗
submitClaim             ✓      ✓        ✗       ✓
approveClaim            ✓      ✓        ✗       ✗
rejectClaim             ✓      ✓        ✗       ✗
payClaim                ✓      ✓        ✗       ✗
updateFitnessData       ✓      ✗        ✓       ✗
viewPolicies            ✓      ✓        ✗       ✓*
viewClaims              ✓      ✓        ✗       ✓*
viewFitnessData         ✓      ✓        ✓       ✗
```
*HOLDER can only view own policies/claims

### Data Protection

**Encryption in Transit**:
- HTTPS/TLS for all external connections
- Minimum TLS 1.2

**Encryption at Rest**:
- Database encryption (PostgreSQL native)
- Private key storage in environment variables
- Sensitive data encrypted in database

**Cryptographic Integrity**:
- ECDSA signatures on all transactions
- Merkle tree verification for blocks
- Hash chain linking blocks

### Audit Trail

**Immutable Logging**:
- All state changes logged to audit table
- Includes timestamp, actor, action, old/new values
- Cannot be modified or deleted

**Audit Events**:
- Policy creation, activation, deactivation
- Claim submission, approval, rejection, payment
- Fitness data updates
- Discount calculations
- Access control decisions
- Fraud detection results

## Deployment Architecture

### Development Deployment

```
┌─────────────────────────────────────────┐
│         Docker Compose                  │
│  ┌──────────────────────────────────┐   │
│  │  blockchain-api (FastAPI)        │   │
│  │  Port: 8000                      │   │
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  postgres (SQLite or PostgreSQL) │   │
│  │  Port: 5432                      │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

### Production Deployment

```
┌──────────────────────────────────────────────────────┐
│              Load Balancer (Nginx)                   │
│              Port: 443 (HTTPS)                       │
└──────────────────────────────────────────────────────┘
                      ↓
┌──────────────────────────────────────────────────────┐
│         Docker Swarm / Kubernetes                    │
│  ┌──────────────────────────────────────────────┐   │
│  │  blockchain-api (Multiple Replicas)          │   │
│  │  Port: 8000                                  │   │
│  └──────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────┐   │
│  │  PostgreSQL (Primary + Replicas)             │   │
│  │  Port: 5432                                  │   │
│  └──────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────┐   │
│  │  Redis Cache (Optional)                      │   │
│  │  Port: 6379                                  │   │
│  └──────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────┘
```

### Container Configuration

**Image**: `healthchain-blockchain:latest`

**Resources**:
- CPU: 1-2 cores (development), 2-4 cores (production)
- Memory: 1GB (development), 2-4GB (production)
- Disk: 10GB (development), 50GB+ (production)

**Health Check**:
```
Endpoint: GET /health
Interval: 30 seconds
Timeout: 5 seconds
Retries: 3
```

## Scalability Considerations

### Horizontal Scaling

**API Servers**:
- Multiple API instances behind load balancer
- Stateless design allows easy scaling
- Session state stored in database

**Database**:
- PostgreSQL replication for read scaling
- Connection pooling for concurrent access
- Sharding for very large datasets

### Vertical Scaling

**CPU**:
- Optimize cryptographic operations
- Use hardware acceleration if available
- Profile and optimize hot paths

**Memory**:
- Implement caching strategies
- Limit in-memory state size
- Use database for large datasets

**Disk**:
- Archive old audit logs
- Compress backups
- Implement data retention policies

### Performance Optimization

**Database**:
- Create indexes on frequently queried columns
- Use connection pooling
- Optimize query plans

**Application**:
- Cache frequently accessed data
- Implement response compression
- Use async operations where possible

**Blockchain**:
- Batch transactions into blocks
- Optimize merkle tree calculation
- Cache block validation results

## Performance Characteristics

### Typical Performance Metrics

| Operation | Latency | Throughput |
|-----------|---------|-----------|
| Transaction submission | 50-100ms | 100-1000 tx/s |
| Block creation | 1-5s | 1 block/15s |
| State query | 10-50ms | 1000+ queries/s |
| API response | 100-500ms | 100-1000 req/s |

### Bottlenecks

1. **Cryptographic Operations**: ECDSA signing/verification
2. **Database I/O**: State persistence
3. **Network Latency**: External service calls
4. **Block Creation**: Merkle tree calculation

### Optimization Strategies

1. **Batch Operations**: Group transactions into blocks
2. **Caching**: Cache frequently accessed data
3. **Async Operations**: Use async/await for I/O
4. **Connection Pooling**: Reuse database connections
5. **Hardware Acceleration**: Use CPU-optimized cryptography

## Related Documentation

- [Configuration Guide](CONFIGURATION_GUIDE.md) - Configuration options
- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Deployment procedures
- [Troubleshooting Guide](TROUBLESHOOTING_GUIDE.md) - Common issues and solutions
- [Quick Start Guide](QUICK_START.md) - Quick setup instructions
- [Design Document](.kiro/specs/healthchain-private-blockchain/design.md) - Detailed design
- [Requirements Document](.kiro/specs/healthchain-private-blockchain/requirements.md) - Requirements
