# HealthChain Private Blockchain

A Python-based private blockchain implementation for health insurance operations, replacing Quorum smart contract logic with a lightweight blockchain system using Proof-of-Authority consensus.

## Overview

The HealthChain Private Blockchain provides:

- **Block Creation and Management**: Cryptographically linked blocks with merkle tree validation
- **Transaction Signing**: ECDSA (secp256k1) transaction signing and verification
- **Proof-of-Authority Consensus**: Designated validators approve new blocks
- **State Management**: Persistent state with database backing
- **Business Logic**: Policy, claim, and fitness data management
- **Premium Discounts**: Automatic discount calculation based on fitness metrics
- **Fraud Detection**: Suspicious claim pattern detection
- **Role-Based Access Control**: ADMIN, INSURER, ORACLE, HOLDER roles
- **REST API**: FastAPI endpoints for blockchain interaction
- **Audit Trail**: Immutable audit logs of all state changes

## Project Structure

```
private-blockchain/
├── app/                    # FastAPI application
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── main.py            # FastAPI app initialization
│   └── api/               # API routes
│       ├── __init__.py
│       ├── transactions.py
│       ├── policies.py
│       ├── claims.py
│       ├── fitness.py
│       └── state.py
├── core/                   # Blockchain core logic
│   ├── __init__.py
│   ├── blockchain.py      # Main blockchain implementation
│   ├── block.py           # Block structure and merkle tree
│   ├── transaction.py     # Transaction handling
│   ├── consensus.py       # Proof-of-Authority consensus
│   └── crypto.py          # ECDSA cryptography
├── models/                 # Data models
│   ├── __init__.py
│   ├── schemas.py         # Pydantic schemas
│   ├── entities.py        # Entity models
│   └── enums.py           # Enumerations
├── services/              # Business logic services
│   ├── __init__.py
│   ├── policy_manager.py
│   ├── claim_manager.py
│   ├── fitness_tracker.py
│   ├── discount_calculator.py
│   ├── fraud_detector.py
│   └── audit_logger.py
├── database/              # Database layer
│   ├── __init__.py
│   ├── db.py              # Database connection
│   └── models.py          # SQLAlchemy models
├── tests/                 # Test files
│   ├── __init__.py
│   ├── test_crypto.py
│   ├── test_transaction.py
│   ├── test_block.py
│   ├── test_blockchain.py
│   └── test_consensus.py
├── requirements.txt       # Python dependencies
├── .env.example          # Environment configuration template
└── README.md             # This file
```

## Installation

### Prerequisites

- Python 3.9+
- pip

### Setup

1. Clone the repository and navigate to the private-blockchain directory:

```bash
cd private-blockchain
```

2. Create a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create `.env` file from `.env.example`:

```bash
cp .env.example .env
```

5. Generate validator keys (optional, for production):

```bash
python -c "from core.crypto import CryptoManager; priv, pub = CryptoManager.generate_keypair(); print(f'Private Key:\n{priv}\n\nPublic Key:\n{pub}')"
```

## Configuration

Edit `.env` file to configure:

- **DATABASE_URL**: Database connection string (default: SQLite)
- **API_HOST**: API host (default: 0.0.0.0)
- **API_PORT**: API port (default: 8000)
- **VALIDATOR_ADDRESS**: Validator address
- **VALIDATOR_PRIVATE_KEY**: Validator's private key
- **LOG_LEVEL**: Logging level (DEBUG, INFO, WARNING, ERROR)
- **CORS_ORIGINS**: Allowed CORS origins

## Running the Application

### Development

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Transactions

- `POST /transactions` - Submit a new transaction
- `GET /transactions/{tx_id}` - Get transaction details
- `GET /transactions` - List all transactions

### Policies

- `POST /policies` - Create a new policy
- `GET /policies/{policy_id}` - Get policy details
- `GET /policies` - List all policies
- `PUT /policies/{policy_id}/activate` - Activate a policy
- `PUT /policies/{policy_id}/deactivate` - Deactivate a policy

### Claims

- `POST /claims` - Submit a new claim
- `GET /claims/{claim_id}` - Get claim details
- `GET /claims` - List all claims
- `PUT /claims/{claim_id}/approve` - Approve a claim
- `PUT /claims/{claim_id}/reject` - Reject a claim
- `PUT /claims/{claim_id}/pay` - Pay a claim

### Fitness

- `POST /fitness` - Submit fitness data
- `GET /fitness/{user_id}` - Get fitness data for user
- `GET /fitness/{user_id}/discount` - Get calculated discount

### Blockchain

- `GET /blocks` - List all blocks
- `GET /blocks/{block_index}` - Get specific block
- `GET /state` - Get current blockchain state
- `GET /health` - Health check

## Testing

### Run all tests

```bash
pytest
```

### Run specific test file

```bash
pytest tests/test_crypto.py
```

### Run with coverage

```bash
pytest --cov=. --cov-report=html
```

### Run property-based tests

```bash
pytest tests/test_properties.py -v
```

## Architecture

### Blockchain Core

The blockchain core consists of:

1. **Blocks**: Immutable containers for transactions with merkle tree validation
2. **Transactions**: Cryptographically signed units of work
3. **Consensus**: Proof-of-Authority mechanism for block validation
4. **State**: Persistent state management with database backing

### Business Logic

The business logic layer implements:

1. **Policy Management**: Create, activate, deactivate policies
2. **Claim Management**: Submit, approve, reject, pay claims
3. **Fitness Tracking**: Track fitness data and calculate wellness metrics
4. **Discount Calculation**: Calculate premium discounts based on fitness
5. **Fraud Detection**: Detect suspicious claim patterns
6. **Audit Logging**: Record all state changes

### Security

- **Transaction Signing**: All transactions signed with ECDSA (secp256k1)
- **Nonce Validation**: Prevent replay attacks with nonce checking
- **Access Control**: Role-based permissions (ADMIN, INSURER, ORACLE, HOLDER)
- **Audit Trail**: Immutable audit logs of all changes
- **Input Validation**: Comprehensive validation of all inputs

## Development Roadmap

### Phase 1: Core Infrastructure ✓
- Project structure and configuration
- Database setup
- Cryptography module

### Phase 2: Blockchain Foundation ✓
- Transaction handling
- Block creation and validation
- Proof-of-Authority consensus

### Phase 3: State Management
- State manager implementation
- Database persistence
- State recovery

### Phase 4: Business Logic
- Policy manager
- Claim manager
- Fitness tracker
- Discount calculator
- Fraud detector
- Audit logger

### Phase 5: REST API
- Transaction endpoints
- Policy endpoints
- Claim endpoints
- Fitness endpoints
- Blockchain endpoints

### Phase 6: Integration
- Fitness API service integration
- Document verification service integration
- Frontend integration

### Phase 7: Testing
- Unit tests
- Integration tests
- Property-based tests
- API tests

### Phase 8: Deployment
- Docker configuration
- Deployment scripts
- Documentation

## Troubleshooting

### Database Issues

If you encounter database errors, try:

```bash
# Remove existing database
rm healthchain.db

# Restart the application
python -m uvicorn app.main:app --reload
```

### Cryptography Issues

If you encounter cryptography errors:

```bash
# Reinstall cryptography
pip install --upgrade cryptography
```

### Port Already in Use

If port 8000 is already in use:

```bash
# Use a different port
python -m uvicorn app.main:app --reload --port 8001
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Write tests
4. Submit a pull request

## License

This project is part of the HealthChain ecosystem.

## Support

For issues and questions, please refer to the main HealthChain documentation.
