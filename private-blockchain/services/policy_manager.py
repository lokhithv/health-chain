"""Policy management service"""

import logging
import uuid
from decimal import Decimal
from typing import Dict, Any, Tuple, Optional
from datetime import datetime

from core.state_manager import StateManager
from core.transaction import Transaction
from models.enums import PolicyStatus, TransactionAction

logger = logging.getLogger("healthchain")


class PolicyManager:
    """Manages policy-related transactions and operations"""

    def __init__(self, state_manager: StateManager):
        """
        Initialize policy manager

        Args:
            state_manager: State manager instance
        """
        self.state_manager = state_manager

    def handle_create_policy(
        self, transaction: Transaction
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Handle createPolicy transaction

        Args:
            transaction: Transaction containing policy creation data

        Returns:
            Tuple of (success, message, policy_id)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            holder_id = data.get("holder_id")
            coverage_amount = Decimal(str(data.get("coverage_amount", 0)))
            premium = Decimal(str(data.get("premium", 0)))

            # Validate data
            if not holder_id:
                return False, "holder_id is required", None

            if coverage_amount <= 0:
                return False, "coverage_amount must be positive", None

            if premium <= 0:
                return False, "premium must be positive", None

            # Generate policy ID
            policy_id = f"POL-{str(uuid.uuid4())[:8].upper()}"

            # Create policy in state
            success, message = self.state_manager.create_policy(
                policy_id=policy_id,
                holder_id=holder_id,
                coverage_amount=coverage_amount,
                premium=premium,
                discount_percentage=0.0,
            )

            if success:
                logger.info(
                    f"Policy {policy_id} created via transaction {transaction.id}"
                )
                return True, f"Policy {policy_id} created successfully", policy_id
            else:
                return False, message, None

        except Exception as e:
            logger.error(f"Failed to handle createPolicy transaction: {e}")
            return False, f"Failed to create policy: {str(e)}", None

    def handle_activate_policy(
        self, transaction: Transaction
    ) -> Tuple[bool, str]:
        """
        Handle activatePolicy transaction

        Args:
            transaction: Transaction containing policy activation data

        Returns:
            Tuple of (success, message)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            policy_id = data.get("policy_id")

            # Validate data
            if not policy_id:
                return False, "policy_id is required"

            # Get policy
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Check if already active
            if policy["status"] == PolicyStatus.ACTIVE.value:
                return False, f"Policy {policy_id} is already active"

            # Update policy status
            success, message = self.state_manager.update_policy_status(
                policy_id, PolicyStatus.ACTIVE.value
            )

            if success:
                logger.info(
                    f"Policy {policy_id} activated via transaction {transaction.id}"
                )
                return True, f"Policy {policy_id} activated successfully"
            else:
                return False, message

        except Exception as e:
            logger.error(f"Failed to handle activatePolicy transaction: {e}")
            return False, f"Failed to activate policy: {str(e)}"

    def handle_deactivate_policy(
        self, transaction: Transaction
    ) -> Tuple[bool, str]:
        """
        Handle deactivatePolicy transaction

        Args:
            transaction: Transaction containing policy deactivation data

        Returns:
            Tuple of (success, message)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            policy_id = data.get("policy_id")

            # Validate data
            if not policy_id:
                return False, "policy_id is required"

            # Get policy
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Check if already inactive
            if policy["status"] == PolicyStatus.INACTIVE.value:
                return False, f"Policy {policy_id} is already inactive"

            # Update policy status
            success, message = self.state_manager.update_policy_status(
                policy_id, PolicyStatus.INACTIVE.value
            )

            if success:
                logger.info(
                    f"Policy {policy_id} deactivated via transaction {transaction.id}"
                )
                return True, f"Policy {policy_id} deactivated successfully"
            else:
                return False, message

        except Exception as e:
            logger.error(f"Failed to handle deactivatePolicy transaction: {e}")
            return False, f"Failed to deactivate policy: {str(e)}"

    def validate_policy_creation(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate policy creation data

        Args:
            data: Policy creation data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("holder_id"):
            return False, "holder_id is required"

        try:
            coverage_amount = Decimal(str(data.get("coverage_amount", 0)))
            if coverage_amount <= 0:
                return False, "coverage_amount must be positive"
        except (ValueError, TypeError):
            return False, "coverage_amount must be a valid decimal"

        try:
            premium = Decimal(str(data.get("premium", 0)))
            if premium <= 0:
                return False, "premium must be positive"
        except (ValueError, TypeError):
            return False, "premium must be a valid decimal"

        return True, ""

    def validate_policy_activation(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate policy activation data

        Args:
            data: Policy activation data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("policy_id"):
            return False, "policy_id is required"

        return True, ""

    def validate_policy_deactivation(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate policy deactivation data

        Args:
            data: Policy deactivation data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("policy_id"):
            return False, "policy_id is required"

        return True, ""

    def get_policy(self, policy_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a policy

        Args:
            policy_id: Policy ID

        Returns:
            Policy data if found, None otherwise
        """
        return self.state_manager.get_policy(policy_id)

    def get_policies_by_holder(self, holder_id: str) -> list:
        """
        Get all policies for a holder

        Args:
            holder_id: Holder ID

        Returns:
            List of policies
        """
        return self.state_manager.get_policies_by_holder(holder_id)

    def get_all_policies(self) -> list:
        """
        Get all policies

        Returns:
            List of all policies
        """
        return self.state_manager.get_all_policies()

    def validate_policy_state_transition(
        self, policy_id: str, new_status: str
    ) -> Tuple[bool, str]:
        """
        Validate policy state transition

        Args:
            policy_id: Policy ID
            new_status: New status

        Returns:
            Tuple of (is_valid, error_message)
        """
        policy = self.state_manager.get_policy(policy_id)
        if not policy:
            return False, f"Policy {policy_id} not found"

        current_status = policy["status"]

        # Define valid transitions
        valid_transitions = {
            PolicyStatus.ACTIVE.value: [PolicyStatus.INACTIVE.value],
            PolicyStatus.INACTIVE.value: [PolicyStatus.ACTIVE.value],
        }

        if new_status not in valid_transitions.get(current_status, []):
            return (
                False,
                f"Cannot transition from {current_status} to {new_status}",
            )

        return True, ""
