"""Transaction API endpoints"""

import logging
from typing import Dict, Any, List, Optional
from decimal import Decimal

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field

from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.transaction import Transaction
from models.enums import TransactionStatus, TransactionAction
from app.dependencies import get_blockchain, get_state_manager

logger = logging.getLogger("healthchain")

router = APIRouter()


# Request/Response models
class TransactionRequest(BaseModel):
    """Transaction submission request"""
    sender: str = Field(..., description="Sender address")
    action: str = Field(..., description="Transaction action")
    data: Dict[str, Any] = Field(..., description="Transaction data")
    nonce: Optional[int] = Field(None, description="Transaction nonce")


class TransactionResponse(BaseModel):
    """Transaction response"""
    id: str
    sender: str
    action: str
    data: Dict[str, Any]
    status: str
    timestamp: str
    nonce: int


class TransactionListResponse(BaseModel):
    """Transaction list response"""
    transactions: List[TransactionResponse]
    total: int


# Endpoints
@router.post("", status_code=status.HTTP_201_CREATED)
async def submit_transaction(
    request: TransactionRequest,
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> Dict[str, Any]:
    """
    Submit a new transaction
    
    Args:
        request: Transaction request
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Transaction response with ID and status
    """
    try:
        # Validate action
        try:
            TransactionAction[request.action]
        except KeyError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid action: {request.action}",
            )
        
        # Create transaction
        tx = Transaction(
            sender=request.sender,
            nonce=request.nonce if request.nonce is not None else 0,
            action=request.action,
            data=request.data,
        )
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Transaction {tx.id} submitted successfully")
        
        return {
            "id": tx.id,
            "sender": tx.sender,
            "action": tx.action,
            "status": tx.status,
            "timestamp": tx.timestamp.isoformat(),
            "nonce": tx.nonce,
            "message": "Transaction submitted successfully",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to submit transaction: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit transaction",
        )


@router.get("/{tx_id}")
async def get_transaction(
    tx_id: str,
    blockchain: Blockchain = Depends(get_blockchain),
) -> TransactionResponse:
    """
    Get transaction details
    
    Args:
        tx_id: Transaction ID
        blockchain: Blockchain instance
    
    Returns:
        Transaction details
    """
    try:
        # Search for transaction in blockchain
        for block in blockchain.chain:
            for tx in block.transactions:
                if tx.id == tx_id:
                    return TransactionResponse(
                        id=tx.id,
                        sender=tx.sender,
                        action=tx.action,
                        data=tx.data,
                        status=tx.status,
                        timestamp=tx.timestamp.isoformat(),
                        nonce=tx.nonce,
                    )
        
        # Check transaction pool
        for tx in blockchain.transaction_pool.transactions:
            if tx.id == tx_id:
                return TransactionResponse(
                    id=tx.id,
                    sender=tx.sender,
                    action=tx.action,
                    data=tx.data,
                    status=tx.status,
                    timestamp=tx.timestamp.isoformat(),
                    nonce=tx.nonce,
                )
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction {tx_id} not found",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get transaction {tx_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get transaction",
        )


@router.get("")
async def list_transactions(
    blockchain: Blockchain = Depends(get_blockchain),
    skip: int = 0,
    limit: int = 100,
) -> TransactionListResponse:
    """
    List all transactions
    
    Args:
        blockchain: Blockchain instance
        skip: Number of transactions to skip
        limit: Maximum number of transactions to return
    
    Returns:
        List of transactions
    """
    try:
        transactions = []
        
        # Collect transactions from all blocks
        for block in blockchain.chain:
            for tx in block.transactions:
                transactions.append(
                    TransactionResponse(
                        id=tx.id,
                        sender=tx.sender,
                        action=tx.action,
                        data=tx.data,
                        status=tx.status,
                        timestamp=tx.timestamp.isoformat(),
                        nonce=tx.nonce,
                    )
                )
        
        # Add pending transactions
        for tx in blockchain.transaction_pool.transactions:
            transactions.append(
                TransactionResponse(
                    id=tx.id,
                    sender=tx.sender,
                    action=tx.action,
                    data=tx.data,
                    status=tx.status,
                    timestamp=tx.timestamp.isoformat(),
                    nonce=tx.nonce,
                )
            )
        
        # Apply pagination
        total = len(transactions)
        transactions = transactions[skip : skip + limit]
        
        return TransactionListResponse(
            transactions=transactions,
            total=total,
        )
    
    except Exception as e:
        logger.error(f"Failed to list transactions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list transactions",
        )


@router.get("/pending/all")
async def get_pending_transactions(
    blockchain: Blockchain = Depends(get_blockchain),
) -> Dict[str, Any]:
    """
    Get pending transactions
    
    Args:
        blockchain: Blockchain instance
    
    Returns:
        List of pending transactions
    """
    try:
        pending = []
        
        for tx in blockchain.transaction_pool.transactions:
            pending.append({
                "id": tx.id,
                "sender": tx.sender,
                "action": tx.action,
                "data": tx.data,
                "status": tx.status,
                "timestamp": tx.timestamp.isoformat(),
                "nonce": tx.nonce,
            })
        
        return {
            "pending_transactions": pending,
            "total": len(pending),
        }
    
    except Exception as e:
        logger.error(f"Failed to get pending transactions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get pending transactions",
        )
