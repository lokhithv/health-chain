"""Blockchain API endpoints"""

import logging
from typing import Dict, Any, List

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel

from core.blockchain import Blockchain
from core.state_manager import StateManager
from app.dependencies import get_blockchain, get_state_manager

logger = logging.getLogger("healthchain")

router = APIRouter()


# Response models
class BlockResponse(BaseModel):
    """Block response"""
    index: int
    timestamp: str
    transactions: List[Dict[str, Any]]
    previous_hash: str
    merkle_root: str
    validator: str
    nonce: int
    hash: str


class BlockListResponse(BaseModel):
    """Block list response"""
    blocks: List[BlockResponse]
    total: int


class StateResponse(BaseModel):
    """State response"""
    policies: Dict[str, Any]
    claims: Dict[str, Any]
    fitness_data: Dict[str, Any]
    accounts: Dict[str, Any]


class BlockchainStatsResponse(BaseModel):
    """Blockchain statistics response"""
    total_blocks: int
    total_transactions: int
    pending_transactions: int
    total_policies: int
    total_claims: int
    total_fitness_data: int


# Endpoints
@router.get("/blocks")
async def list_blocks(
    blockchain: Blockchain = Depends(get_blockchain),
    skip: int = 0,
    limit: int = 100,
) -> BlockListResponse:
    """
    List all blocks
    
    Args:
        blockchain: Blockchain instance
        skip: Number of blocks to skip
        limit: Maximum number of blocks to return
    
    Returns:
        List of blocks
    """
    try:
        blocks = []
        
        for block in blockchain.chain:
            blocks.append({
                "index": block.index,
                "timestamp": block.timestamp.isoformat(),
                "transactions": [
                    {
                        "id": tx.id,
                        "sender": tx.sender,
                        "action": tx.action,
                        "nonce": tx.nonce,
                        "status": tx.status,
                    }
                    for tx in block.transactions
                ],
                "previous_hash": block.previous_hash,
                "merkle_root": block.merkle_root,
                "validator": block.validator,
                "nonce": block.nonce,
                "hash": block.hash,
            })
        
        total = len(blocks)
        blocks = blocks[skip : skip + limit]
        
        return BlockListResponse(
            blocks=blocks,
            total=total,
        )
    
    except Exception as e:
        logger.error(f"Failed to list blocks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list blocks",
        )


@router.get("/blocks/{block_index}")
async def get_block(
    block_index: int,
    blockchain: Blockchain = Depends(get_blockchain),
) -> BlockResponse:
    """
    Get specific block
    
    Args:
        block_index: Block index
        blockchain: Blockchain instance
    
    Returns:
        Block details
    """
    try:
        if block_index < 0 or block_index >= len(blockchain.chain):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Block {block_index} not found",
            )
        
        block = blockchain.chain[block_index]
        
        return BlockResponse(
            index=block.index,
            timestamp=block.timestamp.isoformat(),
            transactions=[
                {
                    "id": tx.id,
                    "sender": tx.sender,
                    "action": tx.action,
                    "nonce": tx.nonce,
                    "status": tx.status,
                }
                for tx in block.transactions
            ],
            previous_hash=block.previous_hash,
            merkle_root=block.merkle_root,
            validator=block.validator,
            nonce=block.nonce,
            hash=block.hash,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get block {block_index}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get block",
        )


@router.get("/state")
async def get_state(
    state_manager: StateManager = Depends(get_state_manager),
) -> StateResponse:
    """
    Get current blockchain state
    
    Args:
        state_manager: State manager instance
    
    Returns:
        Current state
    """
    try:
        return StateResponse(
            policies=state_manager._policies_cache or {},
            claims=state_manager._claims_cache or {},
            fitness_data=state_manager._fitness_data_cache or {},
            accounts={},
        )
    
    except Exception as e:
        logger.error(f"Failed to get state: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get state",
        )


@router.get("/stats")
async def get_stats(
    blockchain: Blockchain = Depends(get_blockchain),
    state_manager: StateManager = Depends(get_state_manager),
) -> BlockchainStatsResponse:
    """
    Get blockchain statistics
    
    Args:
        blockchain: Blockchain instance
        state_manager: State manager instance
    
    Returns:
        Blockchain statistics
    """
    try:
        # Count transactions
        total_transactions = 0
        for block in blockchain.chain:
            total_transactions += len(block.transactions)
        
        # Count pending transactions
        pending_transactions = len(blockchain.transaction_pool.transactions)
        
        # Count entities
        policies = state_manager._state_cache.get("policies", {})
        claims = state_manager._state_cache.get("claims", {})
        fitness_data = state_manager._state_cache.get("fitness_data", {})
        
        return BlockchainStatsResponse(
            total_blocks=len(blockchain.chain),
            total_transactions=total_transactions,
            pending_transactions=pending_transactions,
            total_policies=len(policies),
            total_claims=len(claims),
            total_fitness_data=len(fitness_data),
        )
    
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get stats",
        )


@router.get("/validate")
async def validate_blockchain(
    blockchain: Blockchain = Depends(get_blockchain),
) -> Dict[str, Any]:
    """
    Validate blockchain integrity
    
    Args:
        blockchain: Blockchain instance
    
    Returns:
        Validation result
    """
    try:
        is_valid = blockchain.is_chain_valid()
        
        return {
            "is_valid": is_valid,
            "total_blocks": len(blockchain.chain),
            "message": "Blockchain is valid" if is_valid else "Blockchain is invalid",
        }
    
    except Exception as e:
        logger.error(f"Failed to validate blockchain: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to validate blockchain",
        )
