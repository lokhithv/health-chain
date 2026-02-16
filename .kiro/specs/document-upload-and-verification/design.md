# Design Document: Document Upload and Verification

## Overview

The Document Upload and Verification feature provides a complete workflow for users to submit medical documents as part of insurance claims. The system is built on a three-tier architecture:

1. **Frontend Layer**: React component with client-side file validation
2. **Backend Layer**: FastAPI endpoints for file handling, storage, and verification orchestration
3. **Integration Layer**: Document verification service integration and blockchain recording

The design emphasizes security, reliability, and seamless integration with existing HealthChain components. Documents flow through validation → storage → verification → claim status update → blockchain recording.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React)                          │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  ClaimsManagement Component                              │   │
│  │  - File input with validation                            │   │
│  │  - File type/size validation                             │   │
│  │  - Upload progress tracking                              │   │
│  │  - Error handling and retry logic                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓ (multipart/form-data)
┌─────────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Document Upload Endpoint                                │   │
│  │  - Receive multipart/form-data                           │   │
│  │  - Validate file existence and readability              │   │
│  │  - Generate unique document ID                           │   │
│  │  - Store file in File_Storage                            │   │
│  │  - Record metadata in State_Manager                      │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Document Verification Orchestrator                      │   │
│  │  - Call Document_Verification_Service                    │   │
│  │  - Handle verification results                           │   │
│  │  - Update document status                                │   │
│  │  - Trigger claim eligibility validation                  │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Claim Eligibility Validator                             │   │
│  │  - Validate policy status                                │   │
│  │  - Validate claim amount                                 │   │
│  │  - Check coverage availability                           │   │
│  │  - Update claim status                                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Blockchain Transaction Handler                          │   │
│  │  - Create blockchain transactions                        │   │
│  │  - Record claim decisions                                │   │
│  │  - Update claim status in State_Manager                  │   │
│  │  - Log audit entries                                     │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Integration Services                          │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Document_Verification_Service                           │   │
│  │  - Verify document authenticity                          │   │
│  │  - Perform OCR                                           │   │
│  │  - Check forensic integrity                              │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  State_Manager                                           │   │
│  │  - Persist document metadata                             │   │
│  │  - Persist verification results                          │   │
│  │  - Persist claim status updates                          │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Blockchain                                              │   │
│  │  - Record claim decisions immutably                      │   │
│  │  - Maintain audit trail                                  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. Frontend: DocumentUploadComponent

**Location**: `healthchain-frontend/src/components/DocumentUpload.jsx`

**Responsibilities**:
- Display file upload input
- Validate file type (PDF, JPG, PNG)
- Validate file size (max 5 MB)
- Display validation errors
- Send file to backend via multipart/form-data
- Handle upload progress and errors
- Display upload success/failure feedback

**Key Methods**:
```typescript
validateFileType(file: File): boolean
validateFileSize(file: File): boolean
handleFileSelect(event: Event): void
handleUpload(claimId: string): Promise<UploadResponse>
displayError(message: string): void
displaySuccess(message: string): void
```

**Integration Points**:
- Integrates with ClaimsManagement component
- Calls backend `/api/documents/upload` endpoint
- Displays results to user

### 2. Backend: DocumentUploadHandler

**Location**: `private-blockchain/app/api/documents.py`

**Responsibilities**:
- Receive multipart/form-data POST requests
- Validate file existence and readability
- Generate unique document ID
- Store file in File_Storage
- Record document metadata in State_Manager
- Return document ID and storage path to frontend

**Key Methods**:
```python
def upload_document(
    file: UploadFile,
    claim_id: str,
    sender: str,
    blockchain: Blockchain,
    state_manager: StateManager
) -> Dict[str, Any]

def validate_file_exists(file: UploadFile) -> bool

def generate_document_id() -> str

def store_file(file: UploadFile, document_id: str) -> str

def record_metadata(
    document_id: str,
    filename: str,
    file_size: int,
    mime_type: str,
    claim_id: str,
    sender: str,
    state_manager: StateManager
) -> bool
```

**API Endpoint**:
```
POST /api/documents/upload
Content-Type: multipart/form-data

Parameters:
- file: File (required)
- claim_id: string (required)
- sender: string (required, user address)

Response:
{
  "document_id": "DOC-12345678",
  "filename": "hospital_bill.pdf",
  "file_size": 2048576,
  "storage_path": "/uploads/DOC-12345678.pdf",
  "verification_status": "PENDING",
  "message": "Document uploaded successfully"
}

Error Response (400):
{
  "detail": "File size exceeds 5 MB limit"
}
```

### 3. Backend: DocumentVerificationOrchestrator

**Location**: `private-blockchain/services/document_verification_orchestrator.py`

**Responsibilities**:
- Call Document_Verification_Service with document ID
- Handle verification results
- Update document verification status
- Trigger claim eligibility validation on success
- Update claim status to REJECTED on failure
- Implement retry logic for failed verifications

**Key Methods**:
```python
def verify_document(
    document_id: str,
    document_type: str,
    claim_id: str,
    state_manager: StateManager
) -> Tuple[bool, Dict[str, Any]]

def handle_verification_result(
    document_id: str,
    verification_result: Dict[str, Any],
    claim_id: str,
    state_manager: StateManager
) -> Tuple[bool, str]

def retry_verification(
    document_id: str,
    max_retries: int = 3
) -> Tuple[bool, Dict[str, Any]]
```

**Integration Points**:
- Calls DocumentVerificationClient (existing)
- Updates State_Manager with verification results
- Triggers ClaimEligibilityValidator on success

### 4. Backend: ClaimEligibilityValidator

**Location**: `private-blockchain/services/claim_eligibility_validator.py`

**Responsibilities**:
- Validate policy status (ACTIVE)
- Validate claim amount (> 0)
- Validate claim amount ≤ policy coverage
- Validate claim amount ≤ remaining coverage
- Update claim status (APPROVED/REJECTED)
- Record validation results

**Key Methods**:
```python
def validate_claim_eligibility(
    claim_id: str,
    policy_id: str,
    claim_amount: Decimal,
    state_manager: StateManager
) -> Tuple[bool, str, str]  # (is_valid, reason, new_status)

def validate_policy_status(policy_id: str, state_manager: StateManager) -> Tuple[bool, str]

def validate_claim_amount(
    claim_amount: Decimal,
    policy_id: str,
    state_manager: StateManager
) -> Tuple[bool, str]

def validate_coverage_availability(
    claim_amount: Decimal,
    policy_id: str,
    state_manager: StateManager
) -> Tuple[bool, str]
```

**Validation Rules**:
1. Policy status must be ACTIVE
2. Claim amount must be > 0
3. Claim amount must be ≤ policy coverage amount
4. Claim amount must be ≤ remaining coverage (coverage - claimed)

### 5. Backend: BlockchainTransactionHandler

**Location**: `private-blockchain/services/blockchain_transaction_handler.py`

**Responsibilities**:
- Create blockchain transactions for claim decisions
- Add transactions to blockchain
- Update claim status in State_Manager
- Record audit log entries
- Implement retry logic for failed transactions

**Key Methods**:
```python
def record_claim_decision(
    claim_id: str,
    decision: str,  # APPROVED or REJECTED
    reason: str,
    verification_details: Dict[str, Any],
    blockchain: Blockchain,
    state_manager: StateManager
) -> Tuple[bool, str]

def create_transaction(
    claim_id: str,
    decision: str,
    reason: str,
    verification_details: Dict[str, Any]
) -> Transaction

def retry_transaction(
    transaction: Transaction,
    max_retries: int = 3
) -> Tuple[bool, str]
```

**Transaction Format**:
```python
{
  "action": "APPROVE_CLAIM" or "REJECT_CLAIM",
  "data": {
    "claim_id": "CLM-12345678",
    "reason": "Document verified and claim eligible",
    "verification_details": {
      "document_id": "DOC-12345678",
      "verification_status": "VERIFIED",
      "authenticity_score": 0.95
    }
  }
}
```

### 6. Data Models

**Document Model** (new):
```python
class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True)  # DOC-12345678
    claim_id = Column(String, ForeignKey("claims.id"), nullable=False)
    original_filename = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    storage_path = Column(String, nullable=False)
    file_hash = Column(String, nullable=False)  # SHA-256 for integrity
    verification_status = Column(String, nullable=False, default="PENDING")
    verification_result = Column(Text, nullable=True)  # JSON
    uploaded_by = Column(String, nullable=False)  # User address
    uploaded_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
```

**Claim Model Extension**:
```python
# Add to existing Claim model:
documents = relationship("Document", back_populates="claim")
document_verification_status = Column(String, nullable=False, default="PENDING")
```

## Data Models

### Document Storage Structure

**File Storage Path**: `/uploads/{document_id}.{extension}`

**Document Metadata** (in State_Manager):
```json
{
  "document_id": "DOC-12345678",
  "claim_id": "CLM-87654321",
  "original_filename": "hospital_bill.pdf",
  "file_size": 2048576,
  "mime_type": "application/pdf",
  "storage_path": "/uploads/DOC-12345678.pdf",
  "file_hash": "sha256_hash_value",
  "verification_status": "VERIFIED",
  "verification_result": {
    "status": "VERIFIED",
    "authenticity_score": 0.95,
    "ocr_text": "...",
    "forensic_checks": {
      "metadata_valid": true,
      "no_tampering_detected": true
    }
  },
  "uploaded_by": "0x1234567890abcdef",
  "uploaded_at": "2024-01-15T10:30:00Z",
  "verified_at": "2024-01-15T10:35:00Z"
}
```

### Claim Status Flow with Documents

```
PENDING (initial)
  ↓ (document uploaded and verified)
APPROVED (if all validations pass)
  ↓ (payment processed)
PAID
  
OR

PENDING (initial)
  ↓ (document verification fails OR eligibility check fails)
REJECTED
```

## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property 1: File Upload Idempotence

*For any* valid file and claim ID, uploading the same file multiple times should result in the same document ID and metadata being stored (idempotent operation).

**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 3.1**

### Property 2: Document Verification Round Trip

*For any* uploaded document, the document stored in File_Storage should be retrievable and match the original file (round-trip property: upload → store → retrieve).

**Validates: Requirements 2.4, 2.5, 3.1**

### Property 3: Verification Status Consistency

*For any* document, if verification succeeds, the document verification status should be VERIFIED and the claim should proceed to eligibility validation. If verification fails, the document status should be FAILED and the claim should be REJECTED.

**Validates: Requirements 4.4, 4.5, 4.6, 4.7**

### Property 4: Claim Eligibility Invariant

*For any* approved claim, the claim amount must be ≤ remaining coverage (coverage_amount - claimed_amount), and the policy must be ACTIVE.

**Validates: Requirements 5.2, 5.3, 5.4, 5.5, 5.6**

### Property 5: Claim Status Transition Validity

*For any* claim, state transitions must follow valid paths: PENDING → (APPROVED or REJECTED), APPROVED → PAID, REJECTED → (terminal), PAID → (terminal).

**Validates: Requirements 6.1, 6.2, 6.5**

### Property 6: Blockchain Transaction Immutability

*For any* claim decision (APPROVED or REJECTED), once recorded on the blockchain, the decision cannot be changed and must be retrievable from the blockchain.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

### Property 7: Document Metadata Persistence

*For any* uploaded document, all metadata (filename, size, MIME type, upload timestamp, claim ID) must be persisted in State_Manager and retrievable without loss of information.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 8: Access Control Enforcement

*For any* document access request, the system should only return the document if the requester is the policy holder or an authorized administrator.

**Validates: Requirements 8.1, 8.2, 8.3**

### Property 9: File Integrity Verification

*For any* stored document, the file hash should match the original file hash, indicating the file has not been modified since upload.

**Validates: Requirements 8.5**

### Property 10: Error Recovery Consistency

*For any* failed document verification, the system should retry up to 3 times with exponential backoff, and if all retries fail, the claim should be marked as FAILED_TO_PROCESS.

**Validates: Requirements 7.3, 7.6**

## Error Handling

### File Upload Errors

| Error | Cause | Handling |
|-------|-------|----------|
| File not found | File missing from request | Return 400 with "File not found in request" |
| Invalid file type | File is not PDF/JPG/PNG | Return 400 with "Invalid file type. Allowed: PDF, JPG, PNG" |
| File too large | File exceeds 5 MB | Return 400 with "File size exceeds 5 MB limit" |
| Storage failure | Cannot write to File_Storage | Return 500 with "Failed to store file" and retry |
| Metadata persistence failure | Cannot write to State_Manager | Return 500 with "Failed to persist metadata" and retry |

### Document Verification Errors

| Error | Cause | Handling |
|-------|-------|----------|
| Verification timeout | Service takes too long | Mark as VERIFICATION_PENDING, retry asynchronously |
| Verification failure | Document fails authenticity check | Update status to FAILED, reject claim |
| Service unavailable | Document_Verification_Service down | Retry with exponential backoff (3 times) |
| Invalid response | Service returns malformed response | Log error, mark as VERIFICATION_PENDING, retry |

### Claim Eligibility Errors

| Error | Cause | Handling |
|-------|-------|----------|
| Policy not found | Policy ID doesn't exist | Reject claim with "Policy not found" |
| Policy inactive | Policy status is not ACTIVE | Reject claim with "Policy is not active" |
| Claim amount invalid | Amount ≤ 0 or exceeds coverage | Reject claim with specific reason |
| Insufficient coverage | Remaining coverage < claim amount | Reject claim with "Insufficient coverage" |

### Blockchain Transaction Errors

| Error | Cause | Handling |
|-------|-------|----------|
| Transaction rejected | Blockchain validation failed | Retry up to 3 times with exponential backoff |
| Blockchain unavailable | Cannot connect to blockchain | Retry with exponential backoff, alert admin if all fail |
| State update failure | Cannot update State_Manager | Log error, mark claim as FAILED_TO_PROCESS |

## Testing Strategy

### Unit Testing

Unit tests validate specific examples, edge cases, and error conditions:

1. **File Validation Tests**
   - Valid file types (PDF, JPG, PNG)
   - Invalid file types (DOCX, TXT, EXE)
   - File size boundaries (0 bytes, 5 MB, 5.1 MB)
   - Empty files

2. **Document Storage Tests**
   - Successful file storage
   - Storage path generation
   - File hash calculation
   - Metadata persistence

3. **Verification Result Handling Tests**
   - Successful verification result
   - Failed verification result
   - Malformed verification result
   - Timeout handling

4. **Claim Eligibility Tests**
   - Active policy with sufficient coverage
   - Inactive policy
   - Insufficient coverage
   - Claim amount edge cases (0, negative, exceeds coverage)

5. **Blockchain Transaction Tests**
   - Successful transaction creation
   - Transaction with invalid claim ID
   - Transaction retry logic
   - State update after transaction

6. **Access Control Tests**
   - Policy holder can access own documents
   - Non-policy holder cannot access documents
   - Admin can access any documents
   - Unauthenticated user cannot access documents

### Property-Based Testing

Property-based tests validate universal properties across all inputs:

1. **Property 1: File Upload Idempotence**
   - Generate random files and claim IDs
   - Upload same file twice
   - Verify document ID and metadata are identical
   - Minimum 100 iterations

2. **Property 2: Document Verification Round Trip**
   - Generate random files
   - Upload and store
   - Retrieve and compare with original
   - Verify file hash matches
   - Minimum 100 iterations

3. **Property 3: Verification Status Consistency**
   - Generate random verification results
   - Verify status transitions are correct
   - Verify claim status updates accordingly
   - Minimum 100 iterations

4. **Property 4: Claim Eligibility Invariant**
   - Generate random policies and claims
   - Verify approved claims satisfy invariant
   - Verify rejected claims have valid reason
   - Minimum 100 iterations

5. **Property 5: Claim Status Transition Validity**
   - Generate random claim states
   - Attempt all possible transitions
   - Verify only valid transitions succeed
   - Minimum 100 iterations

6. **Property 6: Blockchain Transaction Immutability**
   - Generate random claim decisions
   - Record on blockchain
   - Retrieve and verify unchanged
   - Minimum 100 iterations

7. **Property 7: Document Metadata Persistence**
   - Generate random document metadata
   - Persist to State_Manager
   - Retrieve and verify all fields match
   - Minimum 100 iterations

8. **Property 8: Access Control Enforcement**
   - Generate random users and documents
   - Attempt access from different users
   - Verify only authorized users succeed
   - Minimum 100 iterations

9. **Property 9: File Integrity Verification**
   - Generate random files
   - Calculate hash before upload
   - Retrieve and calculate hash after
   - Verify hashes match
   - Minimum 100 iterations

10. **Property 10: Error Recovery Consistency**
    - Generate random verification failures
    - Verify retry logic executes correctly
    - Verify exponential backoff timing
    - Verify final state after all retries
    - Minimum 100 iterations

### Testing Configuration

- **Framework**: pytest with pytest-asyncio for async tests
- **Property Testing Library**: Hypothesis for Python
- **Minimum Iterations**: 100 per property test
- **Test Tags**: Each test tagged with feature name and property number
- **Coverage Target**: 85% code coverage minimum

