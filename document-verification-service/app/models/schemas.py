"""
Pydantic schemas for document verification
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """Document types"""
    MEDICAL_BILL = "medical_bill"
    PRESCRIPTION = "prescription"
    LAB_REPORT = "lab_report"
    DISCHARGE_SUMMARY = "discharge_summary"
    INSURANCE_CARD = "insurance_card"
    OTHER = "other"


class VerificationStatus(str, Enum):
    """Verification status"""
    SUBMITTED = "submitted"
    PROCESSING = "processing"
    VERIFIED = "verified"
    REVIEW_REQUIRED = "review_required"
    APPROVED = "approved"
    REJECTED = "rejected"
    FAILED = "failed"


class RiskLevel(str, Enum):
    """Risk assessment levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# Upload Schemas
class DocumentUploadRequest(BaseModel):
    """Document upload request"""
    claim_id: str = Field(..., description="Insurance claim ID")
    document_type: DocumentType
    patient_id: str
    consent_given: bool = Field(..., description="User consent for processing")
    metadata: Optional[Dict[str, Any]] = None


class DocumentUploadResponse(BaseModel):
    """Document upload response"""
    document_id: str
    file_hash: str
    storage_url: Optional[str] = None
    status: VerificationStatus
    uploaded_at: datetime


# OCR Results
class OCRField(BaseModel):
    """Extracted OCR field"""
    field_name: str
    value: str
    confidence: float
    bounding_box: Optional[List[int]] = None


class OCRResult(BaseModel):
    """OCR extraction result"""
    text: str
    confidence: float
    fields: List[OCRField]
    language: str
    page_count: int


# Verification Scores
class VerificationScores(BaseModel):
    """Individual verification scores"""
    ocr_confidence: float = Field(ge=0.0, le=1.0)
    structure_score: float = Field(ge=0.0, le=1.0)
    tamper_score: float = Field(ge=0.0, le=1.0)
    provider_score: float = Field(ge=0.0, le=1.0)
    duplicate_score: float = Field(ge=0.0, le=1.0)
    overall_risk: float = Field(ge=0.0, le=1.0)


# Forensics Results
class TamperDetectionResult(BaseModel):
    """Tamper detection analysis"""
    ela_score: float
    copy_move_detected: bool
    noise_inconsistency: float
    suspicious_regions: List[Dict[str, Any]] = []
    heatmap_url: Optional[str] = None


class DuplicateCheckResult(BaseModel):
    """Duplicate detection result"""
    is_duplicate: bool
    similar_documents: List[str] = []
    similarity_score: float
    perceptual_hash: str


class ProviderValidationResult(BaseModel):
    """Provider validation result"""
    logo_detected: bool
    logo_confidence: float
    template_match_score: float
    provider_id: Optional[str] = None
    provider_name: Optional[str] = None
    registry_verified: bool


# Verification Report
class VerificationReport(BaseModel):
    """Complete verification report"""
    document_id: str
    file_hash: str
    ocr_text_hash: str
    ocr_result: OCRResult
    scores: VerificationScores
    tamper_detection: Optional[TamperDetectionResult] = None
    duplicate_check: Optional[DuplicateCheckResult] = None
    provider_validation: Optional[ProviderValidationResult] = None
    risk_level: RiskLevel
    decision: VerificationStatus
    reason_codes: List[str] = []
    model_version: str
    verified_at: datetime
    reviewer_notes: Optional[str] = None


# Review Schemas
class ReviewDecision(str, Enum):
    """Reviewer decision"""
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_MORE_INFO = "request_more_info"


class ReviewRequest(BaseModel):
    """Review request from reviewer"""
    document_id: str
    decision: ReviewDecision
    notes: str
    reviewer_id: str
    evidence: Optional[Dict[str, Any]] = None


class ReviewResponse(BaseModel):
    """Review response"""
    document_id: str
    decision: ReviewDecision
    reviewed_at: datetime
    reviewer_id: str
    signature: str


# Audit Schemas
class AuditLogEntry(BaseModel):
    """Audit log entry"""
    event_id: str
    document_id: str
    event_type: str
    actor: str
    timestamp: datetime
    details: Dict[str, Any]
    ip_address: Optional[str] = None


class MerkleProof(BaseModel):
    """Merkle proof for audit trail"""
    root_hash: str
    proof: List[str]
    leaf_index: int
    block_number: Optional[int] = None
    transaction_hash: Optional[str] = None


# Blockchain Schemas
class OnChainEvidence(BaseModel):
    """On-chain evidence data"""
    file_hash: str
    ocr_text_hash: str
    risk_score: float
    model_version: str
    timestamp: int
    oracle_signature: str


class ChainlinkRequest(BaseModel):
    """Chainlink oracle request"""
    document_id: str
    file_hash: str
    verification_report_url: str
    callback_address: str
