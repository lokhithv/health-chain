"""Premium discount calculation service"""

import logging
from typing import Dict, Any, Tuple, Optional
from datetime import datetime

from core.state_manager import StateManager
from services.fitness_tracker import FitnessTracker

logger = logging.getLogger("healthchain")


class DiscountCalculator:
    """Calculates premium discounts based on fitness metrics"""

    def __init__(self, state_manager: StateManager, fitness_tracker: FitnessTracker):
        """
        Initialize discount calculator

        Args:
            state_manager: State manager instance
            fitness_tracker: Fitness tracker instance
        """
        self.state_manager = state_manager
        self.fitness_tracker = fitness_tracker

    def calculate_discount(
        self, user_id: str, days: int = 30
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Calculate premium discount for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Tuple of (discount_percentage, details)
        """
        try:
            # Get wellness metrics
            metrics = self.fitness_tracker.calculate_wellness_metrics(user_id, days)

            if metrics["data_points"] == 0:
                return 0.0, {"reason": "No fitness data available"}

            discount = 0.0
            details = {
                "average_steps": metrics["average_steps"],
                "average_heart_rate": metrics["average_heart_rate"],
                "average_sleep": metrics["average_sleep"],
                "data_points": metrics["data_points"],
                "discount_components": {},
            }

            # Steps discount (0-10%)
            if metrics["average_steps"] >= 15000:
                discount += 10
                details["discount_components"]["steps"] = 10
            elif metrics["average_steps"] >= 10000:
                discount += 5
                details["discount_components"]["steps"] = 5

            # Heart rate discount (0-5%)
            if self.fitness_tracker.is_healthy_heart_rate(metrics["average_heart_rate"]):
                discount += 5
                details["discount_components"]["heart_rate"] = 5

            # Sleep discount (0-5%)
            if metrics["average_sleep"] >= 7:
                discount += 5
                details["discount_components"]["sleep"] = 5

            # Cap discount at 20%
            discount = min(discount, 20.0)
            details["total_discount"] = discount

            logger.info(f"Calculated discount for user {user_id}: {discount}%")
            return discount, details

        except Exception as e:
            logger.error(f"Failed to calculate discount for user {user_id}: {e}")
            return 0.0, {"error": str(e)}

    def apply_discount_to_policy(
        self, policy_id: str, user_id: str, days: int = 30
    ) -> Tuple[bool, str, Optional[float]]:
        """
        Apply calculated discount to a policy

        Args:
            policy_id: Policy ID
            user_id: User ID
            days: Number of days to look back

        Returns:
            Tuple of (success, message, discount_percentage)
        """
        try:
            # Get policy
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found", None

            # Calculate discount
            discount, details = self.calculate_discount(user_id, days)

            # Update policy discount
            success, message = self.state_manager.update_policy_discount(
                policy_id, discount
            )

            if success:
                logger.info(
                    f"Applied {discount}% discount to policy {policy_id} for user {user_id}"
                )
                return True, f"Discount {discount}% applied to policy {policy_id}", discount
            else:
                return False, message, None

        except Exception as e:
            logger.error(f"Failed to apply discount to policy {policy_id}: {e}")
            return False, f"Failed to apply discount: {str(e)}", None

    def recalculate_discount(
        self, policy_id: str, user_id: str, days: int = 30
    ) -> Tuple[bool, str, Optional[float]]:
        """
        Recalculate and update discount for a policy

        Args:
            policy_id: Policy ID
            user_id: User ID
            days: Number of days to look back

        Returns:
            Tuple of (success, message, new_discount_percentage)
        """
        return self.apply_discount_to_policy(policy_id, user_id, days)

    def get_discount_for_user(
        self, user_id: str, days: int = 30
    ) -> Dict[str, Any]:
        """
        Get discount information for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Dictionary with discount information
        """
        discount, details = self.calculate_discount(user_id, days)

        return {
            "user_id": user_id,
            "discount_percentage": discount,
            "calculation_date": datetime.utcnow().isoformat(),
            "details": details,
        }

    def get_discount_history(self, policy_id: str) -> list:
        """
        Get discount history for a policy

        Args:
            policy_id: Policy ID

        Returns:
            List of discount changes
        """
        # Get audit logs for policy discount updates
        logs = self.state_manager.get_audit_logs(
            entity_type="Policy", entity_id=policy_id
        )

        discount_history = []
        for log in logs:
            if log["action"] == "UPDATE_POLICY_DISCOUNT":
                discount_history.append({
                    "timestamp": log["timestamp"],
                    "old_discount": log["old_value"].get("discount_percentage") if log["old_value"] else None,
                    "new_discount": log["new_value"].get("discount_percentage") if log["new_value"] else None,
                })

        return discount_history

    def validate_discount_percentage(self, discount: float) -> Tuple[bool, str]:
        """
        Validate discount percentage

        Args:
            discount: Discount percentage

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not isinstance(discount, (int, float)):
            return False, "Discount must be a number"

        if discount < 0 or discount > 20:
            return False, "Discount must be between 0 and 20"

        return True, ""

    def get_discount_tiers(self) -> Dict[str, Dict[str, Any]]:
        """
        Get discount tier information

        Returns:
            Dictionary of discount tiers
        """
        return {
            "steps": {
                "tier_1": {"threshold": 10000, "discount": 5},
                "tier_2": {"threshold": 15000, "discount": 10},
            },
            "heart_rate": {
                "healthy": {"range": "60-100 bpm", "discount": 5},
            },
            "sleep": {
                "healthy": {"threshold": 7, "discount": 5},
            },
            "maximum_discount": 20,
        }
