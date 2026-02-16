"""Policy API endpoints"""

import logging
from typing import Dict, Any, List, Optional
from decimal import Decimal

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field

from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.transaction import Transaction
from services.policy_manager import PolicyManager
from services.document_verification_client import DocumentVerificationClient
from models.enums import TransactionAction
from app.dependencies import get_blockchain, get_state_manager, get_document_verification_client

logger = logging.getLogger("healthchain")

router = APIRouter()


# Request/Response models
class CreatePolicyRequest(BaseModel):
    """Create policy request"""
    sender: str = Field(..., description="Sender address")
    holder_id: str = Field(..., description="Policy holder ID")
    coverage_amount: float = Field(..., gt=0, le=10000000, description="Coverage amount (₹1 to ₹1 crore)")
    premium: float = Field(..., gt=0, description="Monthly premium")


class ActivatePolicyRequest(BaseModel):
    """Activate policy request"""
    sender: str = Field(..., description="Sender address")
    policy_id: str = Field(..., description="Policy ID")


class DeactivatePolicyRequest(BaseModel):
    """Deactivate policy request"""
    sender: str = Field(..., description="Sender address")
    policy_id: str = Field(..., description="Policy ID")


class PolicyResponse(BaseModel):
    """Policy response"""
    id: str
    holder_id: str
    coverage_amount: float
    claimed_amount: float
    remaining_coverage: float
    premium: float
    discount_percentage: float
    status: str
    created_at: str
    updated_at: str


class PolicyListResponse(BaseModel):
    """Policy list response"""
    policies: List[PolicyResponse]
    total: int


# Endpoints
@router.post("", status_code=status.HTTP_201_CREATED)
async def create_policy(
    request: CreatePolicyRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Create a new policy
    
    Args:
        request: Create policy request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Policy creation response
    """
    try:
        logger.info(f"Creating policy for holder {request.holder_id}")
        
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,  # Nonce for replay protection
            action=TransactionAction.CREATE_POLICY.name,
            data={
                "holder_id": request.holder_id,
                "coverage_amount": request.coverage_amount,
                "premium": request.premium,
            },
        )
        
        logger.debug(f"Transaction created: {tx.id}")
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            logger.warning(f"Failed to add transaction to blockchain: {message}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.debug(f"Transaction added to blockchain: {tx.id}")
        
        # Handle transaction
        policy_manager = PolicyManager(state_manager)
        success, message, policy_id = policy_manager.handle_create_policy(tx)
        
        if not success:
            logger.warning(f"Failed to handle create policy transaction: {message}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Policy {policy_id} created successfully for holder {request.holder_id}")
        
        return {
            "policy_id": policy_id,
            "transaction_id": tx.id,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to create policy: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create policy: {str(e)}",
        )


@router.get("/{policy_id}")
async def get_policy(
    policy_id: str,
    state_manager: StateManager = Depends(get_state_manager),
) -> PolicyResponse:
    """
    Get policy details
    
    Args:
        policy_id: Policy ID
        state_manager: State manager instance
    
    Returns:
        Policy details
    """
    try:
        policy = state_manager.get_policy(policy_id)
        
        if not policy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Policy {policy_id} not found",
            )
        
        return PolicyResponse(
            id=policy["id"],
            holder_id=policy["holder_id"],
            coverage_amount=float(policy["coverage_amount"]),
            claimed_amount=float(policy.get("claimed_amount", 0)),
            remaining_coverage=float(policy["coverage_amount"]) - float(policy.get("claimed_amount", 0)),
            premium=float(policy["premium"]),
            discount_percentage=policy["discount_percentage"],
            status=policy["status"],
            created_at=policy["created_at"],
            updated_at=policy["updated_at"],
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get policy {policy_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get policy",
        )


@router.get("")
async def list_policies(
    state_manager: StateManager = Depends(get_state_manager),
    skip: int = 0,
    limit: int = 100,
) -> PolicyListResponse:
    """
    List all policies
    
    Args:
        state_manager: State manager instance
        skip: Number of policies to skip
        limit: Maximum number of policies to return
    
    Returns:
        List of policies
    """
    try:
        policies = state_manager.get_all_policies()
        
        total = len(policies)
        policies = policies[skip : skip + limit]
        
        return PolicyListResponse(
            policies=[
                PolicyResponse(
                    id=p["id"],
                    holder_id=p["holder_id"],
                    coverage_amount=float(p["coverage_amount"]),
                    claimed_amount=float(p.get("claimed_amount", 0)),
                    remaining_coverage=float(p["coverage_amount"]) - float(p.get("claimed_amount", 0)),
                    premium=float(p["premium"]),
                    discount_percentage=p["discount_percentage"],
                    status=p["status"],
                    created_at=p["created_at"],
                    updated_at=p["updated_at"],
                )
                for p in policies
            ],
            total=total,
        )
    
    except Exception as e:
        logger.error(f"Failed to list policies: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list policies",
        )


@router.get("/holder/{holder_id}")
async def get_policies_by_holder(
    holder_id: str,
    state_manager: StateManager = Depends(get_state_manager),
) -> PolicyListResponse:
    """
    Get policies by holder
    
    Args:
        holder_id: Holder ID
        state_manager: State manager instance
    
    Returns:
        List of policies for holder
    """
    try:
        policies = state_manager.get_policies_by_holder(holder_id)
        
        return PolicyListResponse(
            policies=[
                PolicyResponse(
                    id=p["id"],
                    holder_id=p["holder_id"],
                    coverage_amount=float(p["coverage_amount"]),
                    claimed_amount=float(p.get("claimed_amount", 0)),
                    remaining_coverage=float(p["coverage_amount"]) - float(p.get("claimed_amount", 0)),
                    premium=float(p["premium"]),
                    discount_percentage=p["discount_percentage"],
                    status=p["status"],
                    created_at=p["created_at"],
                    updated_at=p["updated_at"],
                )
                for p in policies
            ],
            total=len(policies),
        )
    
    except Exception as e:
        logger.error(f"Failed to get policies for holder {holder_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get policies",
        )


@router.put("/{policy_id}/activate", status_code=status.HTTP_200_OK)
async def activate_policy(
    policy_id: str,
    request: ActivatePolicyRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Activate a policy
    
    Args:
        policy_id: Policy ID
        request: Activate policy request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Activation response
    """
    try:
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,
            action=TransactionAction.ACTIVATE_POLICY.name,
            data={"policy_id": policy_id},
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        policy_manager = PolicyManager(state_manager)
        success, message = policy_manager.handle_activate_policy(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Policy {policy_id} activated successfully")
        
        return {
            "policy_id": policy_id,
            "transaction_id": tx.id,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to activate policy {policy_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate policy",
        )


@router.put("/{policy_id}/deactivate", status_code=status.HTTP_200_OK)
async def deactivate_policy(
    policy_id: str,
    request: DeactivatePolicyRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Deactivate a policy
    
    Args:
        policy_id: Policy ID
        request: Deactivate policy request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Deactivation response
    """
    try:
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=0,
            action=TransactionAction.DEACTIVATE_POLICY.name,
            data={"policy_id": policy_id},
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        policy_manager = PolicyManager(state_manager)
        success, message = policy_manager.handle_deactivate_policy(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Policy {policy_id} deactivated successfully")
        
        return {
            "policy_id": policy_id,
            "transaction_id": tx.id,
            "message": message,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to deactivate policy {policy_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate policy",
        )


@router.delete("/{policy_id}", status_code=status.HTTP_200_OK)
async def delete_policy(
    policy_id: str,
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Delete a policy
    
    Args:
        policy_id: Policy ID
        state_manager: State manager instance
    
    Returns:
        Deletion response
    """
    try:
        # Check if policy exists
        policy = state_manager.get_policy(policy_id)
        if not policy:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Policy {policy_id} not found",
            )
        
        # Check for pending or approved claims
        claims = state_manager.get_claims_by_policy(policy_id)
        active_claims = [c for c in claims if c["status"] in ["PENDING", "APPROVED"]]
        
        if active_claims:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete policy with {len(active_claims)} active claim(s). Please resolve all claims first.",
            )
        
        # Delete policy from state
        success, message = state_manager.delete_policy(policy_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Policy {policy_id} deleted successfully")
        
        return {
            "policy_id": policy_id,
            "message": "Policy deleted successfully",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete policy {policy_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete policy",
        )


# Document Verification Integration endpoints

@router.post("/{policy_id}/validate-documents", status_code=status.HTTP_200_OK)
async def validate_policy_documents(
    policy_id: str,
    state_manager: StateManager = Depends(get_state_manager),
    doc_client: DocumentVerificationClient = Depends(get_document_verification_client),
) -> Dict[str, Any]:
    """
    Validate all documents for a policy
    
    Args:
        policy_id: Policy ID to validate documents for
        state_manager: State manager instance
        doc_client: Document verification client instance
    
    Returns:
        Validation result
    """
    try:
        success, message = doc_client.validate_policy_documents(policy_id, state_manager)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Documents validated for policy {policy_id}")
        
        return {
            "policy_id": policy_id,
            "message": message,
            "success": True,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to validate documents for policy {policy_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to validate documents",
        )


@router.get("/{policy_id}/document-status/{document_id}", response_model=Dict[str, Any])
async def get_document_verification_status(
    policy_id: str,
    document_id: str,
    doc_client: DocumentVerificationClient = Depends(get_document_verification_client),
) -> Dict[str, Any]:
    """
    Get document verification status
    
    Args:
        policy_id: Policy ID
        document_id: Document ID to get status for
        doc_client: Document verification client instance
    
    Returns:
        Document verification status
    """
    try:
        status_info = doc_client.get_verification_status(document_id)
        
        logger.info(f"Retrieved verification status for document {document_id}")
        
        return {
            "policy_id": policy_id,
            "document_id": document_id,
            **status_info,
        }
    
    except Exception as e:
        logger.error(f"Failed to get verification status for document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get verification status",
        )


@router.get("/{policy_id}/document-result/{document_id}", response_model=Dict[str, Any])
async def get_document_verification_result(
    policy_id: str,
    document_id: str,
    doc_client: DocumentVerificationClient = Depends(get_document_verification_client),
) -> Dict[str, Any]:
    """
    Get document verification result
    
    Args:
        policy_id: Policy ID
        document_id: Document ID to get result for
        doc_client: Document verification client instance
    
    Returns:
        Document verification result
    """
    try:
        result_info = doc_client.get_verification_result(document_id)
        
        logger.info(f"Retrieved verification result for document {document_id}")
        
        return {
            "policy_id": policy_id,
            "document_id": document_id,
            **result_info,
        }
    
    except Exception as e:
        logger.error(f"Failed to get verification result for document {document_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get verification result",
        )
