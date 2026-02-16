"""Pydantic schemas for API requests and responses"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from decimal import Decimal
from pydantic import BaseModel, Field

from models.enums import (
    TransactionStatus,
    TransactionAction,
    PolicyStatus,
    ClaimStatus,
    UserRole,
)


# Transaction Schemas


class TransactionDataBase(BaseModel):
    """Base transaction data"""

    pass


class CreatePolicyData(TransactionDataBase):
    """Data for createPolicy transaction"""

    holder_id: str
    coverage_amount: Decimal
    premium: Decimal


class ActivatePolicyData(TransactionDataBase):
    """Data for activatePolicy transaction"""

    policy_id: str


class DeactivatePolicyData(TransactionDataBase):
    """Data for deactivatePolicy transaction"""

    policy_id: str


class SubmitClaimData(TransactionDataBase):
    """Data for submitClaim transaction"""

    policy_id: str
    amount: Decimal
    description: str


class ApproveClaimData(TransactionDataBase):
    """Data for approveClaim transaction"""

    claim_id: str


class RejectClaimData(TransactionDataBase):
    """Data for rejectClaim transaction"""

    claim_id: str


class PayClaimData(TransactionDataBase):
    """Data for payClaim transaction"""

    claim_id: str


class UpdateFitnessDataData(TransactionDataBase):
    """Data for updateFitnessData transaction"""

    user_id: str
    steps: int
    heart_rate: int
    sleep_hours: float


class TransactionRequest(BaseModel):
    """Transaction submission request"""

    sender: str
    nonce: int
    action: TransactionAction
    data: Dict[str, Any]
    signature: Optional[str] = None


class TransactionResponse(BaseModel):
    """Transaction response"""

    id: str
    timestamp: datetime
    sender: str
    nonce: int
    action: TransactionAction
    data: Dict[str, Any]
    signature: str
    status: TransactionStatus

    class Config:
        from_attributes = True


# Policy Schemas


class PolicyRequest(BaseModel):
    """Policy creation request"""

    holder_id: str
    coverage_amount: Decimal
    premium: Decimal


class PolicyResponse(BaseModel):
    """Policy response"""

    id: str
    holder_id: str
    coverage_amount: Decimal
    premium: Decimal
    discount_percentage: float
    status: PolicyStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Claim Schemas


class ClaimRequest(BaseModel):
    """Claim submission request"""

    policy_id: str
    amount: Decimal
    description: str


class ClaimResponse(BaseModel):
    """Claim response"""

    id: str
    policy_id: str
    amount: Decimal
    description: str
    status: ClaimStatus
    fraud_risk_score: float
    created_at: datetime
    updated_at: datetime
    paid_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Fitness Schemas


class FitnessDataRequest(BaseModel):
    """Fitness data submission request"""

    user_id: str
    steps: int
    heart_rate: int
    sleep_hours: float


class FitnessDataResponse(BaseModel):
    """Fitness data response"""

    id: str
    user_id: str
    steps: int
    heart_rate: int
    sleep_hours: float
    timestamp: datetime

    class Config:
        from_attributes = True


class DiscountResponse(BaseModel):
    """Discount calculation response"""

    user_id: str
    discount_percentage: float
    calculation_timestamp: datetime


# Block Schemas


class BlockResponse(BaseModel):
    """Block response"""

    index: int
    timestamp: datetime
    transactions: List[TransactionResponse]
    previous_hash: str
    merkle_root: str
    validator: str
    validator_signature: str
    nonce: int
    hash: str

    class Config:
        from_attributes = True


# State Schemas


class StateResponse(BaseModel):
    """Current blockchain state response"""

    policies: List[PolicyResponse]
    claims: List[ClaimResponse]
    fitness_data: List[FitnessDataResponse]
    block_count: int
    transaction_count: int
    last_block_hash: str
    last_block_timestamp: datetime


# Error Schemas


class ErrorResponse(BaseModel):
    """Error response"""

    error: str
    message: str
    details: Optional[str] = None


# User and Role Schemas


class UserRequest(BaseModel):
    """User creation request"""

    address: str
    role: UserRole
    public_key: str


class UserResponse(BaseModel):
    """User response"""

    id: str
    address: str
    role: UserRole
    public_key: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RoleRequest(BaseModel):
    """Role creation request"""

    name: str
    description: Optional[str] = None
    permissions: List[str]


class RoleResponse(BaseModel):
    """Role response"""

    id: str
    name: str
    description: Optional[str] = None
    permissions: List[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Health Check


class HealthResponse(BaseModel):
    """Health check response"""

    status: str
    timestamp: datetime
    version: str
    blockchain_height: int
