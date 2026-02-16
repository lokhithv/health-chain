"""Claim API endpoints"""

import logging
from typing import Dict, Any, List, Optional

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field, validator

from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.transaction import Transaction
from services.claim_manager import ClaimManager
from services.fraud_detector import FraudDetector
from models.enums import TransactionAction
from app.dependencies import get_blockchain, get_state_manager
from app.validators import RequestValidator, ValidationError

logger = logging.getLogger("healthchain")

router = APIRouter()


# Request/Response models
class SubmitClaimRequest(BaseModel):
    """Submit claim request"""
    sender: str = Field(..., description="Sender address")
    policy_id: str = Field(..., description="Policy ID")
    amount: float = Field(..., gt=0, description="Claim amount (must be > 0)")
    description: str = Field(..., min_length=1, max_length=500, description="Claim description")
    
    @validator('sender')
    def validate_sender(cls, v):
        try:
            return RequestValidator.validate_address(v, "sender")
        except ValidationError as e:
            raise ValueError(str(e))
    
    @validator('policy_id')
    def validate_policy_id(cls, v):
        try:
            return RequestValidator.validate_id(v, "policy_id")
        except ValidationError as e:
            raise ValueError(str(e))
    
    @validator('amount')
    def validate_amount(cls, v):
        try:
            from decimal import Decimal
            RequestValidator.validate_decimal(
                Decimal(str(v)),
                "amount",
                min_value=Decimal("0.01"),
                max_value=Decimal("999999999.99"),
            )
            return v
        except ValidationError as e:
            raise ValueError(str(e))


class ApprovClaimRequest(BaseModel):
    """Approve claim request"""
    sender: str = Field(..., description="Sender address")
    claim_id: str = Field(..., description="Claim ID")
    
    @validator('sender')
    def validate_sender(cls, v):
        try:
            return RequestValidator.validate_address(v, "sender")
        except ValidationError as e:
            raise ValueError(str(e))
    
    @validator('claim_id')
    def validate_claim_id(cls, v):
        try:
            return RequestValidator.validate_id(v, "claim_id")
        except ValidationError as e:
            raise ValueError(str(e))


class RejectClaimRequest(BaseModel):
    """Reject claim request"""
    sender: str = Field(..., description="Sender address")
    claim_id: str = Field(..., description="Claim ID")
    
    @validator('sender')
    def validate_sender(cls, v):
        try:
            return RequestValidator.validate_address(v, "sender")
        except ValidationError as e:
            raise ValueError(str(e))
    
    @validator('claim_id')
    def validate_claim_id(cls, v):
        try:
            return RequestValidator.validate_id(v, "claim_id")
        except ValidationError as e:
            raise ValueError(str(e))


class PayClaimRequest(BaseModel):
    """Pay claim request"""
    sender: str = Field(..., description="Sender address")
    claim_id: str = Field(..., description="Claim ID")
    
    @validator('sender')
    def validate_sender(cls, v):
        try:
            return RequestValidator.validate_address(v, "sender")
        except ValidationError as e:
            raise ValueError(str(e))
    
    @validator('claim_id')
    def validate_claim_id(cls, v):
        try:
            return RequestValidator.validate_id(v, "claim_id")
        except ValidationError as e:
            raise ValueError(str(e))


class ClaimResponse(BaseModel):
    """Claim response"""
    id: str
    policy_id: str
    amount: float
    description: str
    status: str
    fraud_risk_score: float
    created_at: str
    updated_at: str


class ClaimListResponse(BaseModel):
    """Claim list response"""
    claims: List[ClaimResponse]
    total: int


# Endpoints
@router.post("", status_code=status.HTTP_201_CREATED)
async def submit_claim(
    request: SubmitClaimRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Submit a new claim
    
    Args:
        request: Submit claim request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Claim submission response
    """
    try:
        # Validate that policy exists
        policy = state_manager.get_policy(request.policy_id)
        if not policy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Policy {request.policy_id} not found",
            )
        
        # Validate that sender is the policy holder
        if policy["holder_id"] != request.sender:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the policy holder can submit claims for this policy",
            )
        
        # Validate that policy is active
        if policy["status"] != "ACTIVE":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Policy {request.policy_id} is not active",
            )
        
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,
            action=TransactionAction.SUBMIT_CLAIM.name,
            data={
                "policy_id": request.policy_id,
                "amount": request.amount,
                "description": request.description,
            },
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        claim_manager = ClaimManager(state_manager)
        success, message, claim_id = claim_manager.handle_submit_claim(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Detect fraud
        fraud_detector = FraudDetector(state_manager)
        fraud_score, fraud_details = fraud_detector.detect_fraud(claim_id, request.policy_id)
        
        # Update fraud score
        state_manager.update_claim_fraud_score(claim_id, fraud_score)
        
        logger.info(f"Claim {claim_id} submitted successfully with fraud score {fraud_score}")
        
        return {
            "claim_id": claim_id,
            "transaction_id": tx.id,
            "fraud_risk_score": fraud_score,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to submit claim: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit claim",
        )


@router.get("/{claim_id}")
async def get_claim(
    claim_id: str,
    state_manager: StateManager = Depends(get_state_manager),
) -> ClaimResponse:
    """
    Get claim details
    
    Args:
        claim_id: Claim ID
        state_manager: State manager instance
    
    Returns:
        Claim details
    """
    try:
        claim = state_manager.get_claim(claim_id)
        
        if not claim:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Claim {claim_id} not found",
            )
        
        return ClaimResponse(
            id=claim["id"],
            policy_id=claim["policy_id"],
            amount=float(claim["amount"]),
            description=claim["description"],
            status=claim["status"],
            fraud_risk_score=claim["fraud_risk_score"],
            created_at=claim["created_at"],
            updated_at=claim["updated_at"],
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get claim {claim_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get claim",
        )


@router.get("")
async def list_claims(
    state_manager: StateManager = Depends(get_state_manager),
    skip: int = 0,
    limit: int = 100,
) -> ClaimListResponse:
    """
    List all claims
    
    Args:
        state_manager: State manager instance
        skip: Number of claims to skip
        limit: Maximum number of claims to return
    
    Returns:
        List of claims
    """
    try:
        claims = state_manager.get_all_claims()
        
        total = len(claims)
        claims = claims[skip : skip + limit]
        
        return ClaimListResponse(
            claims=[
                ClaimResponse(
                    id=c["id"],
                    policy_id=c["policy_id"],
                    amount=float(c["amount"]),
                    description=c["description"],
                    status=c["status"],
                    fraud_risk_score=c["fraud_risk_score"],
                    created_at=c["created_at"],
                    updated_at=c["updated_at"],
                )
                for c in claims
            ],
            total=total,
        )
    
    except Exception as e:
        logger.error(f"Failed to list claims: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list claims",
        )


@router.get("/policy/{policy_id}")
async def get_claims_by_policy(
    policy_id: str,
    state_manager: StateManager = Depends(get_state_manager),
) -> ClaimListResponse:
    """
    Get claims by policy
    
    Args:
        policy_id: Policy ID
        state_manager: State manager instance
    
    Returns:
        List of claims for policy
    """
    try:
        claims = state_manager.get_claims_by_policy(policy_id)
        
        return ClaimListResponse(
            claims=[
                ClaimResponse(
                    id=c["id"],
                    policy_id=c["policy_id"],
                    amount=float(c["amount"]),
                    description=c["description"],
                    status=c["status"],
                    fraud_risk_score=c["fraud_risk_score"],
                    created_at=c["created_at"],
                    updated_at=c["updated_at"],
                )
                for c in claims
            ],
            total=len(claims),
        )
    
    except Exception as e:
        logger.error(f"Failed to get claims for policy {policy_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get claims",
        )


@router.put("/{claim_id}/approve", status_code=status.HTTP_200_OK)
async def approve_claim(
    claim_id: str,
    request: ApprovClaimRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Approve a claim
    
    Args:
        claim_id: Claim ID
        request: Approve claim request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Approval response
    """
    try:
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,
            action=TransactionAction.APPROVE_CLAIM.name,
            data={"claim_id": claim_id},
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        claim_manager = ClaimManager(state_manager)
        success, message = claim_manager.handle_approve_claim(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Claim {claim_id} approved successfully")
        
        return {
            "claim_id": claim_id,
            "transaction_id": tx.id,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to approve claim {claim_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to approve claim",
        )


@router.put("/{claim_id}/reject", status_code=status.HTTP_200_OK)
async def reject_claim(
    claim_id: str,
    request: RejectClaimRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Reject a claim
    
    Args:
        claim_id: Claim ID
        request: Reject claim request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Rejection response
    """
    try:
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,
            action=TransactionAction.REJECT_CLAIM.name,
            data={"claim_id": claim_id},
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        claim_manager = ClaimManager(state_manager)
        success, message = claim_manager.handle_reject_claim(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Claim {claim_id} rejected successfully")
        
        return {
            "claim_id": claim_id,
            "transaction_id": tx.id,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to reject claim {claim_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reject claim",
        )


@router.put("/{claim_id}/pay", status_code=status.HTTP_200_OK)
async def pay_claim(
    claim_id: str,
    request: PayClaimRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Pay a claim
    
    Args:
        claim_id: Claim ID
        request: Pay claim request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Payment response
    """
    try:
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,
            action=TransactionAction.PAY_CLAIM.name,
            data={"claim_id": claim_id},
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        claim_manager = ClaimManager(state_manager)
        success, message = claim_manager.handle_pay_claim(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Claim {claim_id} paid successfully")
        
        return {
            "claim_id": claim_id,
            "transaction_id": tx.id,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to pay claim {claim_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to pay claim",
        )


@router.delete("/{claim_id}", status_code=status.HTTP_200_OK)
async def delete_claim(
    claim_id: str,
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Delete a claim (only PENDING claims can be deleted)
    
    Args:
        claim_id: Claim ID
        state_manager: State manager instance
    
    Returns:
        Deletion response
    """
    try:
        # Get claim
        claim = state_manager.get_claim(claim_id)
        
        if not claim:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Claim {claim_id} not found",
            )
        
        # Only allow deletion of PENDING claims
        if claim["status"] != "PENDING":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete claim with status {claim['status']}. Only PENDING claims can be deleted.",
            )
        
        # Delete claim from state
        success, message = state_manager.delete_claim(claim_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Claim {claim_id} deleted successfully")
        
        return {
            "claim_id": claim_id,
            "message": f"Claim {claim_id} deleted successfully",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete claim {claim_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete claim",
        )
