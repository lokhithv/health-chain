"""Blockchain Transaction Handler for recording claim decisions"""

import logging
import time
from typing import Dict, Tuple, Optional, Any
from datetime import datetime

from core.blockchain import Blockchain
from core.transaction import Transaction
from core.state_manager import StateManager
from models.enums import TransactionAction

logger = logging.getLogger("healthchain")


class BlockchainTransactionHandler:
    """Handles blockchain transactions for claim decisions"""

    def __init__(self, blockchain: Blockchain, state_manager: StateManager):
        """
        Initialize blockchain transaction handler

        Args:
            blockchain: Blockchain instance
            state_manager: StateManager instance
        """
        self.blockchain = blockchain
        self.state_manager = state_manager
        self.max_retries = 3
        self.base_backoff = 1  # seconds

    def record_claim_decision(
        self,
        claim_id: str,
        decision: str,
        reason: str,
        verification_details: Dict[str, Any],
        sender: str,
    ) -> Tuple[bool, str]:
        """
        Record a claim decision on the blockchain

        Args:
            claim_id: Claim ID
            decision: Decision (APPROVED or REJECTED)
            reason: Reason for decision
            verification_details: Verification details
            sender: Address of transaction sender

        Returns:
            Tuple of (success: bool, message: str)
        """
        logger.info(f"Recording claim decision for {claim_id}: {decision}")

        # Validate decision
        if decision not in ["APPROVED", "REJECTED"]:
            logger.error(f"Invalid decision: {decision}")
            return False, f"Invalid decision: {decision}"

        # Create transaction
        try:
            transaction = self.create_transaction(
                claim_id, decision, reason, verification_details, sender
            )
        except Exception as e:
            logger.error(f"Failed to create transaction: {e}")
            return False, f"Failed to create transaction: {str(e)}"

        # Add transaction to blockchain with retries
        success, message = self.retry_transaction(transaction)

        if success:
            # Update claim status in state manager
            new_status = "APPROVED" if decision == "APPROVED" else "REJECTED"
            success, msg = self.state_manager.update_claim_status(claim_id, new_status)

            if success:
                logger.info(f"Claim {claim_id} decision recorded on blockchain")
                return True, f"Claim decision recorded: {decision}"
            else:
                logger.error(f"Failed to update claim status: {msg}")
                return False, f"Failed to update claim status: {msg}"
        else:
            logger.error(f"Failed to record transaction: {message}")
            return False, message

    def create_transaction(
        self,
        claim_id: str,
        decision: str,
        reason: str,
        verification_details: Dict[str, Any],
        sender: str,
    ) -> Transaction:
        """
        Create a blockchain transaction for a claim decision

        Args:
            claim_id: Claim ID
            decision: Decision (APPROVED or REJECTED)
            reason: Reason for decision
            verification_details: Verification details
            sender: Address of transaction sender

        Returns:
            Transaction object
        """
        logger.debug(f"Creating transaction for claim {claim_id}")

        # Determine action based on decision
        action = TransactionAction.APPROVE_CLAIM if decision == "APPROVED" else TransactionAction.REJECT_CLAIM

        # Create transaction data
        data = {
            "claim_id": claim_id,
            "decision": decision,
            "reason": reason,
            "verification_details": verification_details,
            "timestamp": datetime.utcnow().isoformat(),
        }

        # Get sender nonce
        nonce = self.blockchain.get_nonce(sender)

        # Create transaction
        transaction = Transaction(
            sender=sender,
            nonce=nonce,
            action=action,
            data=data,
        )

        logger.debug(f"Transaction created: {transaction.id}")
        return transaction

    def retry_transaction(self, transaction: Transaction, max_retries: Optional[int] = None) -> Tuple[bool, str]:
        """
        Add transaction to blockchain with retry logic

        Args:
            transaction: Transaction to add
            max_retries: Maximum retries (uses default if None)

        Returns:
            Tuple of (success: bool, message: str)
        """
        if max_retries:
            self.max_retries = max_retries

        logger.info(f"Adding transaction {transaction.id} to blockchain")

        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Transaction attempt {attempt + 1}/{self.max_retries}")

                # Add transaction to blockchain
                success, message = self.blockchain.add_transaction(transaction)

                if success:
                    logger.info(f"Transaction {transaction.id} added successfully")
                    return True, message

                logger.warning(f"Transaction attempt {attempt + 1} failed: {message}")

                if attempt < self.max_retries - 1:
                    # Calculate exponential backoff
                    backoff_time = self.base_backoff * (2 ** attempt)
                    logger.info(f"Retrying in {backoff_time} seconds...")
                    time.sleep(backoff_time)

            except Exception as e:
                logger.warning(f"Transaction attempt {attempt + 1} error: {e}")

                if attempt < self.max_retries - 1:
                    # Calculate exponential backoff
                    backoff_time = self.base_backoff * (2 ** attempt)
                    logger.info(f"Retrying in {backoff_time} seconds...")
                    time.sleep(backoff_time)
                else:
                    logger.error(f"All transaction attempts failed: {e}")
                    return False, f"Failed to add transaction after {self.max_retries} attempts: {str(e)}"

        return False, f"Failed to add transaction after {self.max_retries} attempts"

    def update_claim_status_after_blockchain(
        self, claim_id: str, decision: str
    ) -> Tuple[bool, str]:
        """
        Update claim status after blockchain recording

        Args:
            claim_id: Claim ID
            decision: Decision (APPROVED or REJECTED)

        Returns:
            Tuple of (success: bool, message: str)
        """
        logger.info(f"Updating claim status after blockchain recording")

        new_status = "APPROVED" if decision == "APPROVED" else "REJECTED"

        success, message = self.state_manager.update_claim_status(claim_id, new_status)

        if success:
            logger.info(f"Claim {claim_id} status updated to {new_status}")
            return True, message
        else:
            logger.error(f"Failed to update claim status: {message}")
            return False, message

    def mark_claim_failed_to_process(self, claim_id: str, reason: str) -> Tuple[bool, str]:
        """
        Mark a claim as FAILED_TO_PROCESS when all retries fail

        Args:
            claim_id: Claim ID
            reason: Reason for failure

        Returns:
            Tuple of (success: bool, message: str)
        """
        logger.error(f"Marking claim {claim_id} as FAILED_TO_PROCESS: {reason}")

        try:
            # Update claim status to FAILED_TO_PROCESS
            success, message = self.state_manager.update_claim_status(claim_id, "FAILED_TO_PROCESS")

            if success:
                logger.error(f"Claim {claim_id} marked as FAILED_TO_PROCESS. Admin alert needed.")
                # In production, this would trigger an admin notification
                return True, f"Claim marked as failed to process: {reason}"
            else:
                logger.error(f"Failed to mark claim as failed: {message}")
                return False, message

        except Exception as e:
            logger.error(f"Error marking claim as failed: {e}")
            return False, str(e)
