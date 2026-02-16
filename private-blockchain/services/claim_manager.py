"""Claim management service"""

import logging
import uuid
from decimal import Decimal
from typing import Dict, Any, Tuple, Optional

from core.state_manager import StateManager
from core.transaction import Transaction
from models.enums import ClaimStatus, TransactionAction

logger = logging.getLogger("healthchain")


class ClaimManager:
    """Manages claim-related transactions and operations"""

    def __init__(self, state_manager: StateManager):
        """
        Initialize claim manager

        Args:
            state_manager: State manager instance
        """
        self.state_manager = state_manager

    def handle_submit_claim(
        self, transaction: Transaction
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Handle submitClaim transaction

        Args:
            transaction: Transaction containing claim submission data

        Returns:
            Tuple of (success, message, claim_id)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            policy_id = data.get("policy_id")
            amount = Decimal(str(data.get("amount", 0)))
            description = data.get("description")

            # Validate data
            if not policy_id:
                return False, "policy_id is required", None

            if amount <= 0:
                return False, "amount must be positive", None

            if not description:
                return False, "description is required", None

            # Check if policy exists
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found", None

            # Check if policy is active
            if policy["status"] != "ACTIVE":
                return False, f"Policy {policy_id} is not active", None

            # Check if claim amount exceeds remaining coverage
            total_coverage = Decimal(str(policy["coverage_amount"]))
            claimed_amount = Decimal(str(policy.get("claimed_amount", 0)))
            remaining_coverage = total_coverage - claimed_amount
            
            if amount > remaining_coverage:
                return False, f"Claim amount exceeds remaining coverage of ₹{remaining_coverage}", None

            # Generate claim ID
            claim_id = f"CLM-{str(uuid.uuid4())[:8].upper()}"

            # Create claim in state
            success, message = self.state_manager.create_claim(
                claim_id=claim_id,
                policy_id=policy_id,
                amount=amount,
                description=description,
                fraud_risk_score=0.0,
            )

            if success:
                logger.info(
                    f"Claim {claim_id} submitted via transaction {transaction.id}"
                )
                return True, f"Claim {claim_id} submitted successfully", claim_id
            else:
                return False, message, None

        except Exception as e:
            logger.error(f"Failed to handle submitClaim transaction: {e}")
            return False, f"Failed to submit claim: {str(e)}", None

    def handle_approve_claim(
        self, transaction: Transaction
    ) -> Tuple[bool, str]:
        """
        Handle approveClaim transaction - reserves coverage

        Args:
            transaction: Transaction containing claim approval data

        Returns:
            Tuple of (success, message)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            claim_id = data.get("claim_id")

            # Validate data
            if not claim_id:
                return False, "claim_id is required"

            # Get claim
            claim = self.state_manager.get_claim(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            # Check if claim is pending
            if claim["status"] != ClaimStatus.PENDING.value:
                return False, f"Claim {claim_id} is not in PENDING status"

            # Check fraud risk score
            if claim["fraud_risk_score"] > 0.7:
                return False, f"Claim {claim_id} has high fraud risk score"

            # Get policy and reserve coverage
            policy_id = claim["policy_id"]
            policy = self.state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Reserve coverage by updating claimed amount
            claim_amount = Decimal(str(claim["amount"]))
            current_claimed = Decimal(str(policy.get("claimed_amount", 0)))
            new_claimed_amount = current_claimed + claim_amount

            # Update policy with reserved amount
            success, message = self.state_manager.update_policy_claimed_amount(
                policy_id, new_claimed_amount
            )

            if not success:
                return False, f"Failed to reserve coverage: {message}"

            # Update claim status
            success, message = self.state_manager.update_claim_status(
                claim_id, ClaimStatus.APPROVED.value
            )

            if success:
                logger.info(
                    f"Claim {claim_id} approved via transaction {transaction.id}. "
                    f"Coverage reserved: ₹{claim_amount} from policy {policy_id}"
                )
                return True, f"Claim {claim_id} approved successfully"
            else:
                return False, message

        except Exception as e:
            logger.error(f"Failed to handle approveClaim transaction: {e}")
            return False, f"Failed to approve claim: {str(e)}"

    def handle_reject_claim(
        self, transaction: Transaction
    ) -> Tuple[bool, str]:
        """
        Handle rejectClaim transaction

        Args:
            transaction: Transaction containing claim rejection data

        Returns:
            Tuple of (success, message)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            claim_id = data.get("claim_id")

            # Validate data
            if not claim_id:
                return False, "claim_id is required"

            # Get claim
            claim = self.state_manager.get_claim(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            # Check if claim is pending
            if claim["status"] != ClaimStatus.PENDING.value:
                return False, f"Claim {claim_id} is not in PENDING status"

            # Update claim status
            success, message = self.state_manager.update_claim_status(
                claim_id, ClaimStatus.REJECTED.value
            )

            if success:
                logger.info(
                    f"Claim {claim_id} rejected via transaction {transaction.id}"
                )
                return True, f"Claim {claim_id} rejected successfully"
            else:
                return False, message

        except Exception as e:
            logger.error(f"Failed to handle rejectClaim transaction: {e}")
            return False, f"Failed to reject claim: {str(e)}"

    def handle_pay_claim(
        self, transaction: Transaction
    ) -> Tuple[bool, str]:
        """
        Handle payClaim transaction - marks claim as paid (coverage already reserved on approval)

        Args:
            transaction: Transaction containing claim payment data

        Returns:
            Tuple of (success, message)
        """
        try:
            # Extract data from transaction
            data = transaction.data
            claim_id = data.get("claim_id")

            # Validate data
            if not claim_id:
                return False, "claim_id is required"

            # Get claim
            claim = self.state_manager.get_claim(claim_id)
            if not claim:
                return False, f"Claim {claim_id} not found"

            # Check if claim is approved
            if claim["status"] != ClaimStatus.APPROVED.value:
                return False, f"Claim {claim_id} is not in APPROVED status"

            # Update claim status to PAID (coverage already deducted on approval)
            success, message = self.state_manager.update_claim_status(
                claim_id, ClaimStatus.PAID.value
            )

            if success:
                logger.info(
                    f"Claim {claim_id} paid via transaction {transaction.id}. "
                    f"Coverage was already reserved on approval."
                )
                return True, f"Claim {claim_id} paid successfully"
            else:
                return False, message

        except Exception as e:
            logger.error(f"Failed to handle payClaim transaction: {e}")
            return False, f"Failed to pay claim: {str(e)}"

    def validate_claim_submission(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate claim submission data

        Args:
            data: Claim submission data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("policy_id"):
            return False, "policy_id is required"

        try:
            amount = Decimal(str(data.get("amount", 0)))
            if amount <= 0:
                return False, "amount must be positive"
        except (ValueError, TypeError):
            return False, "amount must be a valid decimal"

        if not data.get("description"):
            return False, "description is required"

        return True, ""

    def validate_claim_approval(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate claim approval data

        Args:
            data: Claim approval data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("claim_id"):
            return False, "claim_id is required"

        return True, ""

    def validate_claim_rejection(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate claim rejection data

        Args:
            data: Claim rejection data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("claim_id"):
            return False, "claim_id is required"

        return True, ""

    def validate_claim_payment(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Validate claim payment data

        Args:
            data: Claim payment data

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not data.get("claim_id"):
            return False, "claim_id is required"

        return True, ""

    def get_claim(self, claim_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a claim

        Args:
            claim_id: Claim ID

        Returns:
            Claim data if found, None otherwise
        """
        return self.state_manager.get_claim(claim_id)

    def get_claims_by_policy(self, policy_id: str) -> list:
        """
        Get all claims for a policy

        Args:
            policy_id: Policy ID

        Returns:
            List of claims
        """
        return self.state_manager.get_claims_by_policy(policy_id)

    def get_all_claims(self) -> list:
        """
        Get all claims

        Returns:
            List of all claims
        """
        return self.state_manager.get_all_claims()

    def validate_claim_state_transition(
        self, claim_id: str, new_status: str
    ) -> Tuple[bool, str]:
        """
        Validate claim state transition

        Args:
            claim_id: Claim ID
            new_status: New status

        Returns:
            Tuple of (is_valid, error_message)
        """
        claim = self.state_manager.get_claim(claim_id)
        if not claim:
            return False, f"Claim {claim_id} not found"

        current_status = claim["status"]

        # Define valid transitions
        valid_transitions = {
            ClaimStatus.PENDING.value: [
                ClaimStatus.APPROVED.value,
                ClaimStatus.REJECTED.value,
            ],
            ClaimStatus.APPROVED.value: [ClaimStatus.PAID.value],
            ClaimStatus.REJECTED.value: [],
            ClaimStatus.PAID.value: [],
        }

        if new_status not in valid_transitions.get(current_status, []):
            return (
                False,
                f"Cannot transition from {current_status} to {new_status}",
            )

        return True, ""
