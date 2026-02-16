"""Document Verification Service Client for integration with document-verification-service"""

import logging
from typing import Dict, Tuple, Optional, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger("healthchain")


class DocumentVerificationClient:
    """Client for integrating with document-verification-service"""

    def __init__(self, base_url: str, timeout: int = 10, max_retries: int = 3):
        """
        Initialize document verification client

        Args:
            base_url: Base URL of document-verification-service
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

    def verify_document(self, document_id: str, document_type: str) -> Dict[str, Any]:
        """
        Verify a document

        Args:
            document_id: Document ID to verify
            document_type: Type of document (e.g., "policy", "claim", "medical_record")

        Returns:
            Dictionary containing verification result

        Raises:
            requests.RequestException: If request fails
            ValueError: If response is invalid
        """
        try:
            url = f"{self.base_url}/api/verify"
            payload = {
                "document_id": document_id,
                "document_type": document_type,
            }

            logger.debug(f"Verifying document {document_id} of type {document_type}")

            response = self.session.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Successfully verified document {document_id}")

            return data

        except requests.Timeout:
            logger.error(f"Timeout verifying document {document_id}")
            raise
        except requests.ConnectionError:
            logger.error(f"Connection error verifying document {document_id}")
            raise
        except requests.RequestException as e:
            logger.error(f"Request error verifying document {document_id}: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid response format for document {document_id}: {e}")
            raise

    def get_verification_status(self, document_id: str) -> Dict[str, Any]:
        """
        Get verification status for a document

        Args:
            document_id: Document ID to get status for

        Returns:
            Dictionary containing verification status

        Raises:
            requests.RequestException: If request fails
            ValueError: If response is invalid
        """
        try:
            url = f"{self.base_url}/api/verification/{document_id}"
            logger.debug(f"Fetching verification status for document {document_id}")

            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Successfully fetched verification status for document {document_id}")

            return data

        except requests.Timeout:
            logger.error(f"Timeout fetching verification status for document {document_id}")
            raise
        except requests.ConnectionError:
            logger.error(f"Connection error fetching verification status for document {document_id}")
            raise
        except requests.RequestException as e:
            logger.error(f"Request error fetching verification status for document {document_id}: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid response format for document {document_id}: {e}")
            raise

    def get_verification_result(self, document_id: str) -> Dict[str, Any]:
        """
        Get verification result for a document

        Args:
            document_id: Document ID to get result for

        Returns:
            Dictionary containing verification result

        Raises:
            requests.RequestException: If request fails
            ValueError: If response is invalid
        """
        try:
            url = f"{self.base_url}/api/verification/{document_id}/result"
            logger.debug(f"Fetching verification result for document {document_id}")

            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Successfully fetched verification result for document {document_id}")

            return data

        except requests.Timeout:
            logger.error(f"Timeout fetching verification result for document {document_id}")
            raise
        except requests.ConnectionError:
            logger.error(f"Connection error fetching verification result for document {document_id}")
            raise
        except requests.RequestException as e:
            logger.error(f"Request error fetching verification result for document {document_id}: {e}")
            raise
        except ValueError as e:
            logger.error(f"Invalid response format for document {document_id}: {e}")
            raise

    def validate_policy_documents(
        self, policy_id: str, state_manager: Any
    ) -> Tuple[bool, str]:
        """
        Validate all documents for a policy

        Args:
            policy_id: Policy ID to validate documents for
            state_manager: State manager instance for blockchain

        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            logger.info(f"Starting document validation for policy {policy_id}")

            # Get policy from state manager
            policy = state_manager.get_policy(policy_id)
            if not policy:
                return False, f"Policy {policy_id} not found"

            # Get policy documents (assuming they're stored in state)
            documents = state_manager.get_policy_documents(policy_id)
            if not documents:
                return False, f"No documents found for policy {policy_id}"

            # Verify each document
            all_verified = True
            verification_results = []

            for doc in documents:
                try:
                    result = self.verify_document(doc["id"], doc["type"])
                    verification_results.append(result)

                    if not result.get("verified", False):
                        all_verified = False
                        logger.warning(f"Document {doc['id']} verification failed")

                except Exception as e:
                    logger.error(f"Failed to verify document {doc['id']}: {e}")
                    all_verified = False

            # Update policy validation status
            if all_verified:
                state_manager.update_policy_validation_status(policy_id, "VERIFIED")
                logger.info(f"All documents verified for policy {policy_id}")
                return True, f"All documents verified for policy {policy_id}"
            else:
                state_manager.update_policy_validation_status(policy_id, "FAILED")
                logger.warning(f"Document validation failed for policy {policy_id}")
                return False, f"Document validation failed for policy {policy_id}"

        except Exception as e:
            error_msg = f"Failed to validate policy documents: {e}"
            logger.error(error_msg)
            return False, error_msg

    def health_check(self) -> bool:
        """
        Check if document-verification-service is healthy

        Returns:
            True if service is healthy, False otherwise
        """
        try:
            url = f"{self.base_url}/health"
            response = self.session.get(url, timeout=self.timeout)
            is_healthy = response.status_code == 200
            logger.debug(f"Document Verification API health check: {is_healthy}")
            return is_healthy
        except Exception as e:
            logger.warning(f"Document Verification API health check failed: {e}")
            return False
