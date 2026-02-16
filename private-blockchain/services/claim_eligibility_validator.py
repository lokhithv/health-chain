"""Claim Eligibility Validator for validating claim eligibility"""

import logging
from typing import Tuple, Optional
from decimal import Decimal

from core.state_manager import StateManager
from models.enums import PolicyStatus

logger = logging.getLogger("healthchain")


class ClaimEligibilityValidator:
    """Validates claim eligibility based on policy and coverage"""

    def __init__(self, state_manager: StateManager):
        """
        Initialize claim eligibility validator

        Args:
            state_manager: StateManager instance
        """
        self.state_manager = state_manager

    def validate_claim_eligibility(
        self, claim_id: str, policy_id: str, claim_amount: Decimal
    ) -> Tuple[bool, str, str]:
        """
        Validate claim eligibility

        Args:
            claim_id: Claim ID
            policy_id: Policy ID
            claim_amount: Claim amount

        Returns:
            Tuple of (is_valid: bool, reason: str, new_status: str)
        """
        logger.info(f"Validating eligibility for claim {claim_id}")

        # Validate policy status
        is_valid, reason = self.validate_policy_status(policy_id)
        if not is_valid:
            logger.warning(f"Policy validation failed: {reason}")
            return False, reason, "REJECTED"

        # Validate claim amount
        is_valid, reason = self.validate_claim_amount(claim_amount, policy_id)
        if not is_valid:
            logger.warning(f"Claim amount validation failed: {reason}")
            return False, reason, "REJECTED"

        # Validate coverage availability
        is_valid, reason = self.validate_coverage_availability(claim_amount, policy_id)
        if not is_valid:
            logger.warning(f"Coverage availability validation failed: {reason}")
            return False, reason, "REJECTED"

        logger.info(f"Claim {claim_id} is eligible for approval")
        return True, "Claim is eligible", "APPROVED"

    def validate_policy_status(self, policy_id: str) -> Tuple[bool, str]:
        """
        Validate that policy is ACTIVE

        Args:
            policy_id: Policy ID

        Returns:
            Tuple of (is_valid: bool, reason: str)
        """
        try:
            logger.debug(f"Validating policy status for {policy_id}")

            # Get policy from state manager
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Check policy status
            status = policy.get("status")
            if status != "ACTIVE":
                return False, f"Policy is not active (status: {status})"

            logger.debug(f"Policy {policy_id} is active")
            return True, "Policy is active"

        except Exception as e:
            logger.error(f"Error validating policy status: {e}")
            return False, f"Error validating policy: {str(e)}"

    def validate_claim_amount(self, claim_amount: Decimal, policy_id: str) -> Tuple[bool, str]:
        """
        Validate claim amount is valid (> 0 and <= coverage)

        Args:
            claim_amount: Claim amount
            policy_id: Policy ID

        Returns:
            Tuple of (is_valid: bool, reason: str)
        """
        try:
            logger.debug(f"Validating claim amount {claim_amount} for policy {policy_id}")

            # Check claim amount is positive
            if claim_amount <= 0:
                return False, f"Claim amount must be greater than 0 (got {claim_amount})"

            # Get policy
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Check claim amount doesn't exceed coverage
            coverage_amount = Decimal(str(policy.get("coverage_amount", 0)))
            if claim_amount > coverage_amount:
                return False, f"Claim amount {claim_amount} exceeds coverage {coverage_amount}"

            logger.debug(f"Claim amount {claim_amount} is valid")
            return True, "Claim amount is valid"

        except Exception as e:
            logger.error(f"Error validating claim amount: {e}")
            return False, f"Error validating claim amount: {str(e)}"

    def validate_coverage_availability(self, claim_amount: Decimal, policy_id: str) -> Tuple[bool, str]:
        """
        Validate that remaining coverage is sufficient

        Args:
            claim_amount: Claim amount
            policy_id: Policy ID

        Returns:
            Tuple of (is_valid: bool, reason: str)
        """
        try:
            logger.debug(f"Validating coverage availability for policy {policy_id}")

            # Get policy
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Get coverage amounts
            coverage_amount = Decimal(str(policy.get("coverage_amount", 0)))
            claimed_amount = Decimal(str(policy.get("claimed_amount", 0)))

            # Calculate remaining coverage
            remaining_coverage = coverage_amount - claimed_amount

            # Check if claim amount fits in remaining coverage
            if claim_amount > remaining_coverage:
                return False, (
                    f"Insufficient coverage. Claim: {claim_amount}, "
                    f"Remaining: {remaining_coverage}"
                )

            logger.debug(f"Coverage available: {remaining_coverage} >= {claim_amount}")
            return True, "Coverage is available"

        except Exception as e:
            logger.error(f"Error validating coverage availability: {e}")
            return False, f"Error validating coverage: {str(e)}"
