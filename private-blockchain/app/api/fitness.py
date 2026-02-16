"""Fitness API endpoints"""

import logging
from typing import Dict, Any, List

from fastapi import APIRouter, HTTPException, status, Depends, Body
from pydantic import BaseModel, Field

from core.blockchain import Blockchain
from core.state_manager import StateManager
from core.transaction import Transaction
from services.fitness_tracker import FitnessTracker
from services.discount_calculator import DiscountCalculator
from services.fitness_api_client import FitnessAPIClient
from models.enums import TransactionAction
from app.dependencies import get_blockchain, get_state_manager, get_fitness_api_client

logger = logging.getLogger("healthchain")

router = APIRouter()


# Request/Response models
class SubmitFitnessDataRequest(BaseModel):
    """Submit fitness data request"""
    sender: str = Field(..., description="Sender address")
    user_id: str = Field(..., description="User ID")
    steps: int = Field(..., description="Daily steps")
    heart_rate: int = Field(..., description="Average heart rate (bpm)")
    sleep_hours: float = Field(..., description="Sleep duration (hours)")
    user_signature: str = Field(None, description="Optional user wallet signature for demonstration")


class FitnessDataResponse(BaseModel):
    """Fitness data response"""
    id: str
    user_id: str
    steps: int
    heart_rate: int
    sleep_hours: float
    timestamp: str


class FitnessDataListResponse(BaseModel):
    """Fitness data list response"""
    fitness_data: List[FitnessDataResponse]
    total: int


class WellnessMetricsResponse(BaseModel):
    """Wellness metrics response"""
    user_id: str
    average_steps: float
    average_heart_rate: float
    average_sleep: float
    data_points: int
    wellness_score: float


class DiscountResponse(BaseModel):
    """Discount response"""
    user_id: str
    discount_percentage: float
    calculation_date: str
    details: Dict[str, Any]


# Endpoints
@router.post("", status_code=status.HTTP_201_CREATED)
async def submit_fitness_data(
    request: SubmitFitnessDataRequest,
    blockchain: Blockchain = Depends(get_blockchain),
) -> Dict[str, Any]:
    """
    Submit fitness data
    
    Args:
        request: Submit fitness data request
        blockchain: Blockchain instance
    
    Returns:
        Fitness data submission response
    """
    from database.db import SessionLocal
    
    db = SessionLocal()
    try:
        # Create fresh state manager with new database session
        state_manager = StateManager(db)
        
        # Get next nonce for sender
        # blockchain.account_nonces starts at -1 for new senders
        # consensus expects: -1 + 1 = 0 for first transaction
        # But transaction_pool expects: 0 + 1 = 1 for first transaction
        # We need to sync them by initializing pool nonce to -1 for new senders
        current_nonce = blockchain.account_nonces.get(request.sender, -1)
        
        # Initialize pool nonce if sender is new
        if request.sender not in blockchain.transaction_pool.nonces:
            blockchain.transaction_pool.nonces[request.sender] = -1
        
        next_nonce = current_nonce + 1
        
        # Create transaction with nonce
        tx = Transaction(
            sender=request.sender,
            nonce=next_nonce,
            action=TransactionAction.UPDATE_FITNESS_DATA,
            data={
                "user_id": request.user_id,
                "steps": request.steps,
                "heart_rate": request.heart_rate,
                "sleep_hours": request.sleep_hours,
            },
        )
        
        # Sign the transaction with validator's private key
        try:
            private_key, _ = blockchain._get_validator_keys()
            tx.sign(private_key)
        except Exception as e:
            logger.warning(f"Could not sign transaction: {e}. Using placeholder signature.")
            tx.signature = "placeholder_signature"
        
        # Add to blockchain
        success, message = blockchain.add_transaction(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        # Handle transaction
        fitness_tracker = FitnessTracker(state_manager)
        success, message, fitness_id = fitness_tracker.handle_update_fitness_data(tx)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Fitness data {fitness_id} submitted successfully for user {request.user_id}")
        
        # Log user signature if provided (for demonstration purposes)
        if request.user_signature:
            logger.info(f"User wallet signature received: {request.user_signature[:20]}...")
        
        # Calculate wellness points based on fitness data
        points_awarded = 0
        
        # Points for steps (10 points per 10k steps)
        if request.steps >= 10000:
            points_awarded += 10
        
        # Points for workouts (multiples of 2 system)
        # Estimate workouts from heart rate
        estimated_workouts = min(request.heart_rate // 20, 10)  # Max 10 workouts tracked
        
        # Workout points: multiples of 2 (0, 2, 4, 6, 8, 10, 12, 14)
        if estimated_workouts >= 7:
            points_awarded += 14  # 7+ workouts = 14 points (maximum)
        elif estimated_workouts >= 6:
            points_awarded += 12  # 6 workouts = 12 points
        elif estimated_workouts >= 5:
            points_awarded += 10  # 5 workouts = 10 points
        elif estimated_workouts >= 4:
            points_awarded += 8   # 4 workouts = 8 points
        elif estimated_workouts >= 3:
            points_awarded += 6   # 3 workouts = 6 points
        elif estimated_workouts >= 2:
            points_awarded += 4   # 2 workouts = 4 points
        elif estimated_workouts >= 1:
            points_awarded += 2   # 1 workout = 2 points
        # 0 workouts = 0 points
        
        # Points for sleep (15 points for 9+ hours)
        if request.sleep_hours >= 9:
            points_awarded += 15
        
        return {
            "fitness_id": fitness_id,
            "transaction_id": tx.id,
            "message": message,
            "pointsAwarded": points_awarded,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to submit fitness data: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit fitness data: {str(e)}",
        )
    finally:
        db.close()


@router.get("/{user_id}")
async def get_fitness_data(
    user_id: str,
    skip: int = 0,
    limit: int = 100,
) -> FitnessDataListResponse:
    """
    Get fitness data for user
    
    Args:
        user_id: User ID
        skip: Number of records to skip
        limit: Maximum number of records to return
    
    Returns:
        List of fitness data
    """
    from database.db import SessionLocal
    
    db = SessionLocal()
    try:
        state_manager = StateManager(db)
        fitness_tracker = FitnessTracker(state_manager)
        fitness_data = fitness_tracker.get_fitness_data_by_user(user_id)
        
        total = len(fitness_data)
        fitness_data = fitness_data[skip : skip + limit]
        
        return FitnessDataListResponse(
            fitness_data=[
                FitnessDataResponse(
                    id=f["id"],
                    user_id=f["user_id"],
                    steps=f["steps"],
                    heart_rate=f["heart_rate"],
                    sleep_hours=f["sleep_hours"],
                    timestamp=f["timestamp"],
                )
                for f in fitness_data
            ],
            total=total,
        )
    
    except Exception as e:
        logger.error(f"Failed to get fitness data for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get fitness data",
        )
    finally:
        db.close()


@router.get("/{user_id}/recent")
async def get_recent_fitness_data(
    user_id: str,
    days: int = 30,
) -> FitnessDataListResponse:
    """
    Get recent fitness data for user
    
    Args:
        user_id: User ID
        days: Number of days to look back
    
    Returns:
        List of recent fitness data
    """
    from database.db import SessionLocal
    
    db = SessionLocal()
    try:
        state_manager = StateManager(db)
        fitness_tracker = FitnessTracker(state_manager)
        fitness_data = fitness_tracker.get_recent_fitness_data(user_id, days)
        
        return FitnessDataListResponse(
            fitness_data=[
                FitnessDataResponse(
                    id=f["id"],
                    user_id=f["user_id"],
                    steps=f["steps"],
                    heart_rate=f["heart_rate"],
                    sleep_hours=f["sleep_hours"],
                    timestamp=f["timestamp"],
                )
                for f in fitness_data
            ],
            total=len(fitness_data),
        )
    
    except Exception as e:
        logger.error(f"Failed to get recent fitness data for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get fitness data",
        )
    finally:
        db.close()


@router.get("/{user_id}/metrics")
async def get_wellness_metrics(
    user_id: str,
    days: int = 30,
) -> Dict[str, Any]:
    """
    Get wellness metrics for user including points
    
    Args:
        user_id: User ID
        days: Number of days to look back
    
    Returns:
        Wellness metrics with points
    """
    from database.db import SessionLocal
    
    db = SessionLocal()
    try:
        logger.info(f"Getting wellness metrics for user {user_id}")
        state_manager = StateManager(db)
        fitness_tracker = FitnessTracker(state_manager)
        metrics = fitness_tracker.calculate_wellness_metrics(user_id, days)
        wellness_score = fitness_tracker.get_wellness_score(user_id, days)
        
        # Calculate total points earned - MUST match submit_fitness_data logic
        fitness_data_list = fitness_tracker.get_recent_fitness_data(user_id, days)
        logger.info(f"Found {len(fitness_data_list)} fitness records for user {user_id}")
        
        total_earned = 0
        
        for data in fitness_data_list:
            points = 0
            
            # Points for steps (10 points per 10k steps)
            if data["steps"] >= 10000:
                points += 10
            
            # Points for workouts (multiples of 2 system)
            # Estimate workouts from heart rate
            estimated_workouts = min(data["heart_rate"] // 20, 10)  # Max 10 workouts tracked
            
            # Workout points: multiples of 2 (0, 2, 4, 6, 8, 10, 12, 14)
            if estimated_workouts >= 7:
                points += 14  # 7+ workouts = 14 points (maximum)
            elif estimated_workouts >= 6:
                points += 12  # 6 workouts = 12 points
            elif estimated_workouts >= 5:
                points += 10  # 5 workouts = 10 points
            elif estimated_workouts >= 4:
                points += 8   # 4 workouts = 8 points
            elif estimated_workouts >= 3:
                points += 6   # 3 workouts = 6 points
            elif estimated_workouts >= 2:
                points += 4   # 2 workouts = 4 points
            elif estimated_workouts >= 1:
                points += 2   # 1 workout = 2 points
            # 0 workouts = 0 points
            
            # Points for sleep (15 points for 9+ hours)
            if data["sleep_hours"] >= 9:
                points += 15
            
            total_earned += points
            logger.debug(f"Record {data['id']}: steps={data['steps']}, hr={data['heart_rate']}, workouts={estimated_workouts}, sleep={data['sleep_hours']}, points={points}")
        
        # Get redeemed points and calculate current balance
        redeemed_points = state_manager.get_redeemed_points(user_id) or 0
        # Ensure redeemed_points is never negative
        if redeemed_points < 0:
            redeemed_points = 0
        current_balance = max(0, total_earned - redeemed_points)
        
        logger.info(f"Calculated wellness points for {user_id}: total_earned={total_earned}, redeemed={redeemed_points}, current_balance={current_balance}")
        
        return {
            "user_id": user_id,
            "average_steps": metrics["average_steps"],
            "average_heart_rate": metrics["average_heart_rate"],
            "average_sleep": metrics["average_sleep"],
            "data_points": metrics["data_points"],
            "wellness_score": wellness_score,
            "current_balance": current_balance,
            "total_earned": total_earned,
        }
    
    except Exception as e:
        logger.error(f"Failed to get wellness metrics for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get wellness metrics",
        )
    finally:
        db.close()


@router.get("/{user_id}/discount")
async def get_discount(
    user_id: str,
    days: int = 30,
) -> DiscountResponse:
    """
    Get calculated discount for user
    
    Args:
        user_id: User ID
        days: Number of days to look back
    
    Returns:
        Discount information
    """
    from database.db import SessionLocal
    
    db = SessionLocal()
    try:
        state_manager = StateManager(db)
        fitness_tracker = FitnessTracker(state_manager)
        discount_calculator = DiscountCalculator(state_manager, fitness_tracker)
        
        discount_info = discount_calculator.get_discount_for_user(user_id, days)
        
        return DiscountResponse(
            user_id=discount_info["user_id"],
            discount_percentage=discount_info["discount_percentage"],
            calculation_date=discount_info["calculation_date"],
            details=discount_info["details"],
        )
    
    except Exception as e:
        logger.error(f"Failed to get discount for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get discount",
        )
    finally:
        db.close()


class RedeemDiscountRequest(BaseModel):
    """Redeem discount request"""
    user_signature: str = Field(None, description="Optional user wallet signature")


@router.post("/{user_id}/redeem-discount")
async def redeem_discount(
    user_id: str,
    request: RedeemDiscountRequest = Body(default=RedeemDiscountRequest()),
) -> Dict[str, Any]:
    """
    Redeem discount for user (deducts 100 points)
    
    Args:
        user_id: User ID
        request: Request body with optional user_signature
    
    Returns:
        Redemption response
    """
    from database.db import SessionLocal
    
    db = SessionLocal()
    try:
        logger.info(f"Redeeming discount for user {user_id}")
        if request.user_signature:
            logger.info(f"User wallet signature received: {request.user_signature[:20]}...")
        
        state_manager = StateManager(db)
        fitness_tracker = FitnessTracker(state_manager)
        
        # Get current wellness metrics
        fitness_data_list = fitness_tracker.get_recent_fitness_data(user_id, 30)
        
        # Calculate total earned points
        total_earned = 0
        for data in fitness_data_list:
            points = 0
            
            # Points for steps (10 points per 10k steps)
            if data["steps"] >= 10000:
                points += 10
            
            # Points for workouts (multiples of 2 system)
            estimated_workouts = min(data["heart_rate"] // 20, 10)
            
            if estimated_workouts >= 7:
                points += 14
            elif estimated_workouts >= 6:
                points += 12
            elif estimated_workouts >= 5:
                points += 10
            elif estimated_workouts >= 4:
                points += 8
            elif estimated_workouts >= 3:
                points += 6
            elif estimated_workouts >= 2:
                points += 4
            elif estimated_workouts >= 1:
                points += 2
            
            # Points for sleep (15 points for 9+ hours)
            if data["sleep_hours"] >= 9:
                points += 15
            
            total_earned += points
        
        # Get redeemed points and calculate current balance
        redeemed_points = state_manager.get_redeemed_points(user_id) or 0
        # Ensure redeemed_points is never negative
        if redeemed_points < 0:
            redeemed_points = 0
        current_balance = max(0, total_earned - redeemed_points)
        
        logger.info(f"User {user_id}: total_earned={total_earned}, redeemed={redeemed_points}, current_balance={current_balance}")
        
        # Check if user has enough points
        if current_balance < 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough points. You have {current_balance} but need 100.",
            )
        
        # Deduct 100 points by storing redemption record
        new_redeemed_points = redeemed_points + 100
        success = state_manager.set_redeemed_points(user_id, new_redeemed_points)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save redemption record",
            )
        
        logger.info(f"Discount redeemed for user {user_id}: 100 points deducted. New balance: {current_balance - 100}")
        
        return {
            "user_id": user_id,
            "points_redeemed": 100,
            "remaining_points": current_balance - 100,
            "discount_percentage": 5,
            "message": "Discount redeemed successfully! 100 points deducted.",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to redeem discount for user {user_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to redeem discount",
        )
    finally:
        db.close()


# Integration endpoints with fitness-api-service

@router.post("/sync/{user_id}", status_code=status.HTTP_200_OK)
async def sync_fitness_data_from_service(
    user_id: str,
    state_manager: StateManager = Depends(get_state_manager),
    fitness_client: FitnessAPIClient = Depends(get_fitness_api_client),
) -> Dict[str, Any]:
    """
    Sync fitness data from fitness-api-service to blockchain
    
    Args:
        user_id: User ID to sync fitness data for
        state_manager: State manager instance
        fitness_client: Fitness API client instance
    
    Returns:
        Sync result
    """
    try:
        success, message = fitness_client.sync_fitness_data_to_blockchain(
            user_id, state_manager
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=message,
            )
        
        logger.info(f"Fitness data synced for user {user_id}")
        
        return {
            "user_id": user_id,
            "message": message,
            "success": True,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to sync fitness data for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to sync fitness data",
        )


@router.get("/service/{user_id}/wellness", response_model=Dict[str, Any])
async def get_wellness_score_from_service(
    user_id: str,
    fitness_client: FitnessAPIClient = Depends(get_fitness_api_client),
) -> Dict[str, Any]:
    """
    Get wellness score from fitness-api-service
    
    Args:
        user_id: User ID to get wellness score for
        fitness_client: Fitness API client instance
    
    Returns:
        Wellness score information
    """
    try:
        wellness_data = fitness_client.get_wellness_score(user_id)
        
        logger.info(f"Retrieved wellness score for user {user_id}")
        
        return wellness_data
    
    except Exception as e:
        logger.error(f"Failed to get wellness score for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get wellness score",
        )


@router.get("/service/{user_id}/discount", response_model=Dict[str, Any])
async def get_discount_from_service(
    user_id: str,
    fitness_client: FitnessAPIClient = Depends(get_fitness_api_client),
) -> Dict[str, Any]:
    """
    Calculate discount based on fitness data from fitness-api-service
    
    Args:
        user_id: User ID to calculate discount for
        fitness_client: Fitness API client instance
    
    Returns:
        Discount information
    """
    try:
        discount = fitness_client.calculate_discount(user_id)
        
        logger.info(f"Calculated discount {discount}% for user {user_id}")
        
        return {
            "user_id": user_id,
            "discount_percentage": discount,
            "source": "fitness-api-service",
        }
    
    except Exception as e:
        logger.error(f"Failed to calculate discount for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate discount",
        )
