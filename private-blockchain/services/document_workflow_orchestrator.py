"""Document workflow orchestrator for managing the complete document processing pipeline"""

import logging
from typing import Tuple, Dict, Any
from decimal import Decimal

from services.document_verification_orchestrator import DocumentVerificationOrchestrator
from services.claim_eligibility_validator import ClaimEligibilityValidator
from services.blockchain_transaction_handler import BlockchainTransactionHandler
from core.state_manager import StateManager
from core.blockchain import Blockchain

logger = logging.getLogger("healthchain")


class DocumentWorkflowOrchestrator:
    """Orchestrates the complete document verification workflow"""

    def __init__(
        self,
        verification_orchestrator: DocumentVerificationOrchestrator,
        eligibility_validator: ClaimEligibilityValidator,
        blockchain_handler: BlockchainTransactionHandler,
        state_manager: StateManager,
        blockchain: Blockchain,
    ):
        """
        Initialize workflow orchestrator

        Args:
            verification_orchestrator: DocumentVerificationOrchestrator instance
            eligibility_validator: ClaimEligibilityValidator instance
            blockchain_handler: BlockchainTransactionHandler instance
            state_manager: StateManager instance
            blockchain: Blockchain instance
        """
        self.verification_orchestrator = verification_orchestrator
        self.eligibility_validator = eligibility_validator
        self.blockchain_handler = blockchain_handler
        self.state_manager = state_manager
        self.blockchain = blockchain

    def process_document(
        self, document_id: str, claim_id: str, document_type: str = "medical_record"
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Process a document through the complete workflow

        Args:
            document_id: Document ID to process
            claim_id: Associated claim ID
            document_type: Type of document

        Returns:
            Tuple of (success: bool, result: Dict)
        """
        logger.info(f"Starting document workflow for {document_id} (claim: {claim_id})")

        # Step 1: Verify document
        logger.info(f"Step 1: Verifying document {document_id}")
        success, verification_result = self.verification_orchestrator.verify_document(
            document_id, document_type, claim_id
        )

        if not success:
            logger.warning(f"Document verification failed for {document_id}")
            return False, {
                "step": "verification",
                "status": "FAILED",
                "result": verification_result,
            }

        logger.info(f"Document {document_id} verified successfully")

        # Step 2: Validate claim eligibility
        logger.info(f"Step 2: Validating claim eligibility for {claim_id}")
        claim = self.state_manager.get_claim(claim_id)
        if not claim:
            logger.error(f"Claim {claim_id} not found")
            return False, {
                "step": "eligibility",
                "status": "FAILED",
                "error": "Claim not found",
            }

        policy_id = claim.get("policy_id")
        claim_amount = Decimal(str(claim.get("amount", 0)))

        is_eligible, reason, new_status = self.eligibility_validator.validate_claim_eligibility(
            claim_id, policy_id, claim_amount
        )

        if not is_eligible:
            logger.warning(f"Claim {claim_id} is not eligible: {reason}")
            # Update claim status to REJECTED
            self.state_manager.update_claim_status(claim_id, "REJECTED")
            return False, {
                "step": "eligibility",
                "status": "REJECTED",
                "reason": reason,
            }

        logger.info(f"Claim {claim_id} is eligible for approval")

        # Step 3: Record on blockchain
        logger.info(f"Step 3: Recording claim decision on blockchain for {claim_id}")
        sender = claim.get("holder_id", "system")
        
        success, message = self.blockchain_handler.record_claim_decision(
            claim_id=claim_id,
            decision="APPROVED",
            reason="Document verified and claim eligible",
            verification_details=verification_result,
            sender=sender,
        )

        if not success:
            logger.error(f"Failed to record claim decision on blockchain: {message}")
            return False, {
                "step": "blockchain",
                "status": "FAILED",
                "error": message,
            }

        logger.info(f"Claim {claim_id} decision recorded on blockchain successfully")

        return True, {
            "step": "complete",
            "status": "APPROVED",
            "document_id": document_id,
            "claim_id": claim_id,
            "message": "Document processed successfully. Claim approved.",
        }

    def handle_verification_failure(self, document_id: str, claim_id: str) -> bool:
        """
        Handle verification failure by rejecting the claim

        Args:
            document_id: Document ID
            claim_id: Claim ID

        Returns:
            True if handled successfully, False otherwise
        """
        try:
            logger.info(f"Handling verification failure for document {document_id}")

            # Update claim status to REJECTED
            success, msg = self.state_manager.update_claim_status(claim_id, "REJECTED")

            if success:
                logger.info(f"Claim {claim_id} rejected due to verification failure")
                return True
            else:
                logger.error(f"Failed to reject claim: {msg}")
                return False

        except Exception as e:
            logger.error(f"Error handling verification failure: {e}")
            return False

    def handle_eligibility_failure(self, claim_id: str, reason: str) -> bool:
        """
        Handle eligibility failure by rejecting the claim

        Args:
            claim_id: Claim ID
            reason: Reason for rejection

        Returns:
            True if handled successfully, False otherwise
        """
        try:
            logger.info(f"Handling eligibility failure for claim {claim_id}: {reason}")

            # Update claim status to REJECTED
            success, msg = self.state_manager.update_claim_status(claim_id, "REJECTED")

            if success:
                logger.info(f"Claim {claim_id} rejected: {reason}")
                return True
            else:
                logger.error(f"Failed to reject claim: {msg}")
                return False

        except Exception as e:
            logger.error(f"Error handling eligibility failure: {e}")
            return False
