"""Fitness tracking service"""

import logging
import uuid
from typing import Dict, Any, Tuple, Optional, List
from datetime import datetime, timedelta

from core.state_manager import StateManager
from core.transaction import Transaction
from models.enums import TransactionAction

logger = logging.getLogger("healthchain")


class FitnessTracker:
    """Manages fitness data tracking and wellness metrics"""

    def __init__(self, state_manager: StateManager):
        """
        Initialize fitness tracker

        Args:
            state_manager: State manager instance
        """
        self.state_manager = state_manager

    def handle_update_fitness_data(
        self, transaction: Transaction
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Handle updateFitnessData transaction

        Args:
            transaction: Transaction containing fitness data

        Returns:
            Tuple of (success, message, fitness_id)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            user_id = data.get("user_id")
            steps = data.get("steps")
            heart_rate = data.get("heart_rate")
            sleep_hours = data.get("sleep_hours")

            # Validate data
            if not user_id:
                return False, "user_id is required", None

            if not isinstance(steps, int) or steps < 0:
                return False, "steps must be a non-negative integer", None

            if not isinstance(heart_rate, int) or heart_rate < 0 or heart_rate > 220:
                return False, "heart_rate must be between 0 and 220", None

            if not isinstance(sleep_hours, (int, float)) or sleep_hours < 0 or sleep_hours > 24:
                return False, "sleep_hours must be between 0 and 24", None

            # Generate fitness data ID
            fitness_id = f"FIT-{str(uuid.uuid4())[:8].upper()}"

            # Add fitness data to state
            success, message = self.state_manager.add_fitness_data(
                fitness_id=fitness_id,
                user_id=user_id,
                steps=steps,
                heart_rate=heart_rate,
                sleep_hours=sleep_hours,
            )

            if success:
                logger.info(
                    f"Fitness data {fitness_id} added for user {user_id} via transaction {transaction.id}"
                )
                return True, f"Fitness data {fitness_id} added successfully", fitness_id
            else:
                return False, message, None

        except Exception as e:
            logger.error(f"Failed to handle updateFitnessData transaction: {e}")
            return False, f"Failed to update fitness data: {str(e)}", None

    def validate_fitness_data(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate fitness data

        Args:
            data: Fitness data to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("user_id"):
            return False, "user_id is required"

        if not isinstance(data.get("steps"), int) or data.get("steps", -1) < 0:
            return False, "steps must be a non-negative integer"

        if not isinstance(data.get("heart_rate"), int) or not (0 <= data.get("heart_rate", -1) <= 220):
            return False, "heart_rate must be between 0 and 220"

        if not isinstance(data.get("sleep_hours"), (int, float)) or not (0 <= data.get("sleep_hours", -1) <= 24):
            return False, "sleep_hours must be between 0 and 24"

        return True, ""

    def get_fitness_data_by_user(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Get all fitness data for a user

        Args:
            user_id: User ID

        Returns:
            List of fitness data
        """
        return self.state_manager.get_fitness_data_by_user(user_id)

    def get_recent_fitness_data(
        self, user_id: str, days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get recent fitness data for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            List of recent fitness data
        """
        return self.state_manager.get_recent_fitness_data(user_id, days)

    def calculate_average_steps(
        self, user_id: str, days: int = 30
    ) -> float:
        """
        Calculate average steps for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Average steps
        """
        fitness_data = self.get_recent_fitness_data(user_id, days)
        if not fitness_data:
            return 0.0

        total_steps = sum(data["steps"] for data in fitness_data)
        return total_steps / len(fitness_data)

    def calculate_average_heart_rate(
        self, user_id: str, days: int = 30
    ) -> float:
        """
        Calculate average heart rate for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Average heart rate
        """
        fitness_data = self.get_recent_fitness_data(user_id, days)
        if not fitness_data:
            return 0.0

        total_heart_rate = sum(data["heart_rate"] for data in fitness_data)
        return total_heart_rate / len(fitness_data)

    def calculate_average_sleep(
        self, user_id: str, days: int = 30
    ) -> float:
        """
        Calculate average sleep for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Average sleep hours
        """
        fitness_data = self.get_recent_fitness_data(user_id, days)
        if not fitness_data:
            return 0.0

        total_sleep = sum(data["sleep_hours"] for data in fitness_data)
        return total_sleep / len(fitness_data)

    def calculate_wellness_metrics(
        self, user_id: str, days: int = 30
    ) -> Dict[str, float]:
        """
        Calculate wellness metrics for a user

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Dictionary of wellness metrics
        """
        return {
            "average_steps": self.calculate_average_steps(user_id, days),
            "average_heart_rate": self.calculate_average_heart_rate(user_id, days),
            "average_sleep": self.calculate_average_sleep(user_id, days),
            "data_points": len(self.get_recent_fitness_data(user_id, days)),
        }

    def is_healthy_steps(self, average_steps: float) -> bool:
        """
        Check if average steps indicate healthy activity

        Args:
            average_steps: Average steps

        Returns:
            True if healthy, False otherwise
        """
        return average_steps >= 10000

    def is_healthy_heart_rate(self, average_heart_rate: float) -> bool:
        """
        Check if average heart rate is in healthy range

        Args:
            average_heart_rate: Average heart rate

        Returns:
            True if healthy, False otherwise
        """
        return 60 <= average_heart_rate <= 100

    def is_healthy_sleep(self, average_sleep: float) -> bool:
        """
        Check if average sleep is healthy

        Args:
            average_sleep: Average sleep hours

        Returns:
            True if healthy, False otherwise
        """
        return average_sleep >= 7.0

    def get_wellness_score(self, user_id: str, days: int = 30) -> float:
        """
        Calculate wellness score for a user (0-100)

        Args:
            user_id: User ID
            days: Number of days to look back

        Returns:
            Wellness score
        """
        metrics = self.calculate_wellness_metrics(user_id, days)

        if metrics["data_points"] == 0:
            return 0.0

        score = 0.0

        # Steps score (0-33)
        if metrics["average_steps"] >= 15000:
            score += 33
        elif metrics["average_steps"] >= 10000:
            score += 25
        elif metrics["average_steps"] >= 5000:
            score += 15

        # Heart rate score (0-33)
        if self.is_healthy_heart_rate(metrics["average_heart_rate"]):
            score += 33
        elif 50 <= metrics["average_heart_rate"] <= 110:
            score += 20

        # Sleep score (0-34)
        if metrics["average_sleep"] >= 8:
            score += 34
        elif metrics["average_sleep"] >= 7:
            score += 25
        elif metrics["average_sleep"] >= 6:
            score += 15

        return min(score, 100.0)
