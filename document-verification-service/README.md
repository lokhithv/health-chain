# 🏥 HealthChain Document Verification Service

Medical document fraud detection and verification microservice for insurance claims.

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- MongoDB
- Redis
- Tesseract OCR (optional, PaddleOCR is default)

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your configuration

# Start service
python -m app.main
```

Service runs on `http://localhost:8000`

## 📚 API Documentation

Interactive API docs: `http://localhost:8000/docs`

### Key Endpoints

#### Upload Document
```bash
POST /api/v1/upload/document
Content-Type: multipart/form-data

file: <binary>
claim_id: "CLM-001"
document_type: "medical_bill"
patient_id: "PAT-001"
consent_given: true
```

#### Get Status
```bash
GET /api/v1/upload/document/{document_id}/status
```

#### Get Verification Report
```bash
GET /api/v1/verification/report/{document_id}
```

## 🔧 Configuration

Edit `.env` file:

```env
# Storage
STORAGE_TYPE=local  # local, s3, ipfs

# OCR Engine
OCR_ENGINE=paddleocr  # paddleocr, tesseract, easyocr

# Thresholds
AUTO_APPROVE_THRESHOLD=0.9
MANUAL_REVIEW_THRESHOLD=0.6
AUTO_REJECT_THRESHOLD=0.3
```

## 🧪 Testing

```bash
# Run tests
pytest

# Test upload
curl -X POST http://localhost:8000/api/v1/upload/document \
  -F "file=@test.pdf" \
  -F "claim_id=CLM-001" \
  -F "document_type=medical_bill" \
  -F "patient_id=PAT-001" \
  -F "consent_given=true"
```

## 📊 Verification Pipeline

1. **Upload & Validation** - File type, size, virus scan
2. **OCR Extraction** - Text and field extraction
3. **Structure Validation** - Required fields, calculations
4. **Forensics Analysis** - Tamper detection, ELA
5. **Provider Validation** - Logo detection, template matching
6. **Duplicate Detection** - Perceptual hashing
7. **Risk Scoring** - Weighted score calculation
8. **Decision Making** - Auto-approve/review/reject

## 🔐 Security

- AES-256 encryption at rest
- TLS 1.3 in transit
- EXIF metadata stripping
- Virus scanning
- RBAC access control
- Audit logging

## 📈 Monitoring

Metrics endpoint: `http://localhost:9090/metrics`

## 📖 Documentation

See [DOCUMENT-VERIFICATION-IMPLEMENTATION.md](../DOCUMENT-VERIFICATION-IMPLEMENTATION.md) for complete guide.

## 🤝 Integration

### With HealthChain Frontend

```javascript
const response = await fetch('http://localhost:8000/api/v1/upload/document', {
  method: 'POST',
  body: formData
});
```

### With Smart Contract

Service automatically posts verification results to blockchain via oracle.

## 📝 License

MIT
