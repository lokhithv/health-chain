"""Document Verification Orchestrator for managing document verification workflow"""

import logging
import time
from typing import Dict, Tuple, Optional, Any
from datetime import datetime

from services.document_verification_client import DocumentVerificationClient
from core.state_manager import StateManager

logger = logging.getLogger("healthchain")


class DocumentVerificationOrchestrator:
    """Orchestrates document verification workflow with retry logic"""

    def __init__(self, verification_client: DocumentVerificationClient, state_manager: StateManager):
        """
        Initialize document verification orchestrator

        Args:
            verification_client: DocumentVerificationClient instance
            state_manager: StateManager instance
        """
        self.verification_client = verification_client
        self.state_manager = state_manager
        self.max_retries = 3
        self.base_backoff = 1  # seconds

    def verify_document(
        self, document_id: str, document_type: str, claim_id: str
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Verify a document with retry logic

        Args:
            document_id: Document ID to verify
            document_type: Type of document (e.g., "medical_record")
            claim_id: Associated claim ID

        Returns:
            Tuple of (success: bool, result: Dict)
        """
        logger.info(f"Starting verification for document {document_id}")

        # Get document from state manager
        document = self.state_manager.get_document(document_id)
        if not document:
            logger.error(f"Document {document_id} not found")
            return False, {"error": "Document not found"}

        # Update status to VERIFICATION_PENDING
        success, msg = self.state_manager.update_document_verification_status(
            document_id, "VERIFICATION_PENDING"
        )
        if not success:
            logger.error(f"Failed to update document status: {msg}")
            return False, {"error": msg}

        # Attempt verification with retries
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"Verification attempt {attempt + 1}/{self.max_retries} for document {document_id}")

                # Call verification service
                verification_result = self.verification_client.verify_document(document_id, document_type)

                # Handle verification result
                return self.handle_verification_result(document_id, verification_result, claim_id)

            except Exception as e:
                logger.warning(f"Verification attempt {attempt + 1} failed: {e}")

                if attempt < self.max_retries - 1:
                    # Calculate exponential backoff
                    backoff_time = self.base_backoff * (2 ** attempt)
                    logger.info(f"Retrying in {backoff_time} seconds...")
                    time.sleep(backoff_time)
                else:
                    # All retries exhausted
                    logger.error(f"All verification attempts failed for document {document_id}")
                    return self._handle_verification_timeout(document_id, claim_id)

        return False, {"error": "Verification failed after all retries"}

    def handle_verification_result(
        self, document_id: str, verification_result: Dict[str, Any], claim_id: str
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Handle verification result and update document status

        Args:
            document_id: Document ID
            verification_result: Result from verification service
            claim_id: Associated claim ID

        Returns:
            Tuple of (success: bool, result: Dict)
        """
        try:
            # Extract verification status from result
            is_verified = verification_result.get("verified", False)
            status = "VERIFIED" if is_verified else "FAILED"

            # Update document verification status
            success, msg = self.state_manager.update_document_verification_status(
                document_id, status, verification_result
            )

            if not success:
                logger.error(f"Failed to update verification status: {msg}")
                return False, {"error": msg}

            if is_verified:
                logger.info(f"Document {document_id} verified successfully")
                return True, verification_result
            else:
                logger.warning(f"Document {document_id} verification failed")
                # Update claim status to REJECTED
                self._reject_claim(claim_id)
                return False, verification_result

        except Exception as e:
            logger.error(f"Error handling verification result: {e}")
            return False, {"error": str(e)}

    def retry_verification(
        self, document_id: str, document_type: str, claim_id: str, max_retries: Optional[int] = None
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Retry verification for a document

        Args:
            document_id: Document ID to retry
            document_type: Type of document
            claim_id: Associated claim ID
            max_retries: Maximum retries (uses default if None)

        Returns:
            Tuple of (success: bool, result: Dict)
        """
        if max_retries:
            self.max_retries = max_retries

        logger.info(f"Retrying verification for document {document_id}")
        return self.verify_document(document_id, document_type, claim_id)

    def mark_verification_pending(self, document_id: str, claim_id: str) -> Tuple[bool, str]:
        """
        Mark document as verification pending (for timeout scenarios)

        Args:
            document_id: Document ID
            claim_id: Associated claim ID

        Returns:
            Tuple of (success: bool, message: str)
        """
        logger.info(f"Marking document {document_id} as verification pending")

        success, msg = self.state_manager.update_document_verification_status(
            document_id, "VERIFICATION_PENDING"
        )

        if success:
            logger.info(f"Document {document_id} marked as verification pending")
        else:
            logger.error(f"Failed to mark document as pending: {msg}")

        return success, msg

    def _handle_verification_timeout(self, document_id: str, claim_id: str) -> Tuple[bool, Dict[str, Any]]:
        """
        Handle verification timeout by marking as pending for async retry

        Args:
            document_id: Document ID
            claim_id: Associated claim ID

        Returns:
            Tuple of (success: bool, result: Dict)
        """
        logger.warning(f"Verification timeout for document {document_id}, marking as pending")

        success, msg = self.mark_verification_pending(document_id, claim_id)

        if success:
            return False, {
                "error": "Verification timeout",
                "status": "VERIFICATION_PENDING",
                "message": "Document verification is pending. Will retry asynchronously.",
            }
        else:
            return False, {"error": msg}

    def _reject_claim(self, claim_id: str) -> bool:
        """
        Reject a claim due to verification failure

        Args:
            claim_id: Claim ID to reject

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Rejecting claim {claim_id}: Document verification failed")

            # Get claim
            claim = self.state_manager.get_claim(claim_id)
            if not claim:
                logger.error(f"Claim {claim_id} not found")
                return False

            # Update claim status to REJECTED
            success, msg = self.state_manager.update_claim_status(claim_id, "REJECTED")

            if success:
                logger.info(f"Claim {claim_id} rejected: Document verification failed")
                return True
            else:
                logger.error(f"Failed to reject claim: {msg}")
                return False

        except Exception as e:
            logger.error(f"Error rejecting claim: {e}")
            return False
