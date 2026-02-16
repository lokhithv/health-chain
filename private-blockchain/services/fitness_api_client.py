"""Fitness API Service Client for integration with fitness-api-service"""

import logging
import time
from typing import Dict, Tuple, Optional, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("healthchain")


class FitnessAPIClient:
    """Client for integrating with fitness-api-service"""

    def __init__(self, base_url: str, timeout: int = 10, max_retries: int = 3):
        """
        Initialize fitness API client

        Args:
            base_url: Base URL of fitness-api-service
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """
        Create requests session with retry strategy

        Returns:
            Configured requests session
        """
        session = requests.Session()

        # Configure retry strategy with exponential backoff
        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=1,  # 1, 2, 4 seconds between retries
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "PUT", "DELETE"],
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def get_user_fitness_data(self, user_id: str) -> Dict[str, Any]:
        """
        Fetch fitness data from fitness-api-service

        Args:
            user_id: User ID to fetch fitness data for

        Returns:
            Dictionary containing fitness data

        Raises:
            requests.RequestException: If request fails
            ValueError: If response is invalid
        """
        try:
            url = f"{self.base_url}/api/fitness/{user_id}"
            logger.debug(f"Fetching fitness data from {url}")

            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Successfully fetched fitness data for user {user_id}")

            return data

        except requests.Timeout:
            logger.error(f"Timeout fetching fitness data for user {user_id}")
            raise
        except requests.ConnectionError:
            logger.error(f"Connection error fetching fitness data for user {user_id}")
            raise
        except requests.RequestException as e:
            logger.error(f"Request error fetching fitness data for user {user_id}: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid response format for user {user_id}: {e}")
            raise

    def get_wellness_score(self, user_id: str) -> Dict[str, Any]:
        """
        Get wellness score from fitness-api-service

        Args:
            user_id: User ID to get wellness score for

        Returns:
            Dictionary containing wellness score and metrics

        Raises:
            requests.RequestException: If request fails
            ValueError: If response is invalid
        """
        try:
            url = f"{self.base_url}/api/fitness/{user_id}/wellness"
            logger.debug(f"Fetching wellness score from {url}")

            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Successfully fetched wellness score for user {user_id}")

            return data

        except requests.Timeout:
            logger.error(f"Timeout fetching wellness score for user {user_id}")
            raise
        except requests.ConnectionError:
            logger.error(f"Connection error fetching wellness score for user {user_id}")
            raise
        except requests.RequestException as e:
            logger.error(f"Request error fetching wellness score for user {user_id}: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid response format for user {user_id}: {e}")
            raise

    def calculate_discount(self, user_id: str) -> float:
        """
        Calculate discount based on fitness data

        Args:
            user_id: User ID to calculate discount for

        Returns:
            Discount percentage (0-20)

        Raises:
            requests.RequestException: If request fails
            ValueError: If response is invalid
        """
        try:
            # Fetch fitness data
            fitness_data = self.get_user_fitness_data(user_id)

            # Extract metrics
            steps = fitness_data.get("steps", 0)
            heart_rate = fitness_data.get("heart_rate", 0)
            sleep_hours = fitness_data.get("sleep_hours", 0)

            # Calculate discount based on metrics
            discount = 0.0

            # Steps-based discount
            if steps >= 15000:
                discount += 10.0
            elif steps >= 10000:
                discount += 5.0

            # Heart rate-based discount (healthy range: 60-100 bpm)
            if 60 <= heart_rate <= 100:
                discount += 5.0

            # Sleep-based discount
            if sleep_hours >= 7:
                discount += 5.0

            # Cap discount at 20%
            discount = min(discount, 20.0)

            logger.info(f"Calculated discount {discount}% for user {user_id}")

            return discount

        except Exception as e:
            logger.error(f"Failed to calculate discount for user {user_id}: {e}")
            raise

    def sync_fitness_data_to_blockchain(
        self, user_id: str, state_manager: Any
    ) -> Tuple[bool, str]:
        """
        Sync fitness data from fitness-api-service to blockchain

        Args:
            user_id: User ID to sync fitness data for
            state_manager: State manager instance for blockchain

        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            logger.info(f"Starting fitness data sync for user {user_id}")

            # Fetch fitness data from fitness-api-service
            fitness_data = self.get_user_fitness_data(user_id)

            # Validate data
            required_fields = ["steps", "heart_rate", "sleep_hours"]
            for field in required_fields:
                if field not in fitness_data:
                    return False, f"Missing required field: {field}"

            # Create transaction data
            transaction_data = {
                "user_id": user_id,
                "steps": fitness_data["steps"],
                "heart_rate": fitness_data["heart_rate"],
                "sleep_hours": fitness_data["sleep_hours"],
                "source": "fitness-api-service",
            }

            # Store in state manager
            fitness_id = state_manager.create_fitness_data(transaction_data)

            logger.info(f"Successfully synced fitness data {fitness_id} for user {user_id}")

            return True, f"Fitness data synced successfully: {fitness_id}"

        except requests.RequestException as e:
            error_msg = f"Failed to fetch fitness data from service: {e}"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Failed to sync fitness data: {e}"
            logger.error(error_msg)
            return False, error_msg

    def health_check(self) -> bool:
        """
        Check if fitness-api-service is healthy

        Returns:
            True if service is healthy, False otherwise
        """
        try:
            url = f"{self.base_url}/health"
            response = self.session.get(url, timeout=self.timeout)
            is_healthy = response.status_code == 200
            logger.debug(f"Fitness API health check: {is_healthy}")
            return is_healthy
        except Exception as e:
            logger.warning(f"Fitness API health check failed: {e}")
            return False
