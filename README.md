# HealthChain - Private Blockchain Health Insurance Platform

A decentralized health insurance platform built on a custom Python-based private blockchain, featuring fitness tracking integration, wellness rewards, and document verification.

## 🌟 Features

- **Private Blockchain**: Custom Python implementation with Proof-of-Authority consensus
- **Smart Contract Logic**: Automated insurance policies, claims processing, and wellness rewards
- **Fitness Tracking**: Integration with Fitbit and Google Fit APIs
- **Document Verification**: OCR-powered medical document processing
- **Wellness Rewards**: Blockchain-based incentive system for healthy behaviors
- **Premium Discounts**: Automatic premium reductions based on fitness achievements

## 🏗️ Architecture

### Blockchain Layer (Python-based Private Blockchain)
- **HealthChain Logic**: Core insurance policy and claims management
- **FitnessOracle Logic**: Fitness data validation and scoring
- **WellnessRewards Logic**: Token-based reward system
- **DocumentVerification Logic**: Medical document authenticity verification

### Backend Services
- **Private Blockchain Service**: Python FastAPI service with Proof-of-Authority consensus
- **Fitness API Service**: Node.js service for fitness data aggregation
- **Document Verification Service**: Python-based OCR and document processing

### Frontend
- **React Application**: User interface for policy management and claims
- **Blockchain Integration**: Direct interaction with private blockchain via REST API
- **Real-time Updates**: Live fitness data and blockchain state synchronization

## 🚀 Quick Start

### 1. Prerequisites

- Node.js (v16+)
- Python (3.8+)
- pip (Python package manager)

### 2. Set Up Private Blockchain

```bash
cd private-blockchain
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### 3. Start Backend Services

```bash
# Fitness API Service
cd fitness-api-service
npm install
npm start

# Document Verification Service
cd document-verification-service
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### 4. Start Frontend

```bash
cd healthchain-frontend
npm install
npm run dev
```

## 📁 Project Structure

```
health-chain/
├── private-blockchain/              # Python private blockchain implementation
│   ├── app/                        # FastAPI application
│   ├── models/                     # Data models and schemas
│   ├── core/                       # Blockchain core logic
│   └── requirements.txt            # Python dependencies
├── healthchain-frontend/           # React frontend application
│   ├── src/components/            # React components
│   ├── src/contexts/             # Web3 and blockchain contexts
│   └── src/services/             # API service integrations
├── fitness-api-service/            # Node.js fitness data service
│   ├── routes/                   # API endpoints
│   └── services/                 # Business logic
├── document-verification-service/ # Python OCR service
│   ├── app/                      # FastAPI application
│   └── models/                   # ML models for document processing
└── medical-ocr-finetuning/         # OCR model training
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` in each service directory and update:

```bash
# Private Blockchain Configuration
BLOCKCHAIN_RPC_URL=http://localhost:8000
CHAIN_ID=10
NETWORK_NAME=healthchain-private
```

### Network Configuration

The project is configured for a private blockchain:
- **Primary Network**: Chain ID 10, RPC: http://localhost:8000
- **Consensus**: Proof-of-Authority with designated validators

## 🔐 Security Features

- **Private Blockchain**: Enterprise-grade privacy with PoA consensus
- **Role-Based Access**: Transaction-level role management
- **Data Encryption**: Sensitive health data encryption
- **Audit Trail**: Immutable blockchain transaction history
- **ECDSA Signatures**: Cryptographic transaction verification

## 🧪 Testing

```bash
# Test private blockchain
cd private-blockchain
pytest

# Test API services
cd fitness-api-service
npm test

# Test document verification
cd document-verification-service
python -m pytest
```

## 📊 Monitoring

- **Blockchain Explorer**: Monitor blockchain transactions and state
- **Health Metrics**: Track user fitness data and rewards
- **System Logs**: Comprehensive logging across all services

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the [Private Blockchain Setup Guide](PRIVATE_BLOCKCHAIN_SETUP.md)
- Review the documentation in each service directory
- Open an issue for bugs or feature requests

## 🔗 Related Technologies

- [Python FastAPI](https://fastapi.tiangolo.com/)
- [Cryptography Library](https://cryptography.io/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [React](https://reactjs.org/)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)