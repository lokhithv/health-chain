"""Integration tests for document verification workflow"""

import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import Mock, patch
from decimal import Decimal

from services.document_workflow_orchestrator import DocumentWorkflowOrchestrator
from services.document_verification_orchestrator import DocumentVerificationOrchestrator
from services.claim_eligibility_validator import ClaimEligibilityValidator
from services.blockchain_transaction_handler import BlockchainTransactionHandler


# Strategies

@st.composite
def document_ids(draw):
    """Generate valid document IDs"""
    return f"DOC-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def claim_ids(draw):
    """Generate valid claim IDs"""
    return f"CLM-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def policy_ids(draw):
    """Generate valid policy IDs"""
    return f"POL-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def user_addresses(draw):
    """Generate valid Ethereum-like addresses"""
    return f"0x{draw(st.text(alphabet='0123456789abcdef', min_size=40, max_size=40))}"


# Fixtures

@pytest.fixture
def mock_verification_orchestrator():
    """Create mock verification orchestrator"""
    return Mock(spec=DocumentVerificationOrchestrator)


@pytest.fixture
def mock_eligibility_validator():
    """Create mock eligibility validator"""
    return Mock(spec=ClaimEligibilityValidator)


@pytest.fixture
def mock_blockchain_handler():
    """Create mock blockchain handler"""
    return Mock(spec=BlockchainTransactionHandler)


@pytest.fixture
def mock_state_manager():
    """Create mock state manager"""
    return Mock()


@pytest.fixture
def mock_blockchain():
    """Create mock blockchain"""
    return Mock()


@pytest.fixture
def workflow_orchestrator(
    mock_verification_orchestrator,
    mock_eligibility_validator,
    mock_blockchain_handler,
    mock_state_manager,
    mock_blockchain,
):
    """Create workflow orchestrator with mocks"""
    return DocumentWorkflowOrchestrator(
        verification_orchestrator=mock_verification_orchestrator,
        eligibility_validator=mock_eligibility_validator,
        blockchain_handler=mock_blockchain_handler,
        state_manager=mock_state_manager,
        blockchain=mock_blockchain,
    )


# Property Tests

class TestVerificationStatusConsistency:
    """Property 3: Verification Status Consistency
    
    For any document, if verification succeeds, the document verification status 
    should be VERIFIED and the claim should proceed to eligibility validation. 
    If verification fails, the document status should be FAILED and the claim 
    should be REJECTED.
    
    Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7
    """

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        user_address=user_addresses(),
    )
    @settings(max_examples=50)
    def test_successful_verification_proceeds_to_eligibility(
        self,
        workflow_orchestrator,
        mock_verification_orchestrator,
        mock_eligibility_validator,
        mock_state_manager,
        document_id,
        claim_id,
        policy_id,
        user_address,
    ):
        """Test that successful verification proceeds to eligibility check"""
        # Setup: verification succeeds
        verification_result = {
            "verified": True,
            "authenticity_score": 0.95,
            "ocr_text": "Sample",
        }
        mock_verification_orchestrator.verify_document.return_value = (True, verification_result)

        # Setup: claim exists
        mock_state_manager.get_claim.return_value = {
            "id": claim_id,
            "policy_id": policy_id,
            "amount": 50000,
            "holder_id": user_address,
        }

        # Setup: eligibility check passes
        mock_eligibility_validator.validate_claim_eligibility.return_value = (
            True,
            "Claim is eligible",
            "APPROVED",
        )

        # Setup: blockchain recording succeeds
        mock_blockchain_handler.record_claim_decision.return_value = (True, "Recorded")

        # Execute
        success, result = workflow_orchestrator.process_document(document_id, claim_id)

        # Verify: workflow completed successfully
        assert success is True
        assert result["status"] == "APPROVED"
        mock_verification_orchestrator.verify_document.assert_called_once()
        mock_eligibility_validator.validate_claim_eligibility.assert_called_once()
        mock_blockchain_handler.record_claim_decision.assert_called_once()

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
    )
    @settings(max_examples=50)
    def test_failed_verification_rejects_claim(
        self,
        workflow_orchestrator,
        mock_verification_orchestrator,
        mock_state_manager,
        document_id,
        claim_id,
    ):
        """Test that failed verification rejects the claim"""
        # Setup: verification fails
        mock_verification_orchestrator.verify_document.return_value = (
            False,
            {"error": "Verification failed"},
        )

        # Execute
        success, result = workflow_orchestrator.process_document(document_id, claim_id)

        # Verify: workflow failed at verification step
        assert success is False
        assert result["step"] == "verification"
        assert result["status"] == "FAILED"


class TestClaimEligibilityInvariant:
    """Property 4: Claim Eligibility Invariant
    
    For any approved claim, the claim amount must be <= remaining coverage, 
    and the policy must be ACTIVE.
    
    Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7
    """

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        user_address=user_addresses(),
    )
    @settings(max_examples=50)
    def test_ineligible_claim_rejected(
        self,
        workflow_orchestrator,
        mock_verification_orchestrator,
        mock_eligibility_validator,
        mock_state_manager,
        document_id,
        claim_id,
        policy_id,
        user_address,
    ):
        """Test that ineligible claims are rejected"""
        # Setup: verification succeeds
        verification_result = {"verified": True, "authenticity_score": 0.95}
        mock_verification_orchestrator.verify_document.return_value = (True, verification_result)

        # Setup: claim exists
        mock_state_manager.get_claim.return_value = {
            "id": claim_id,
            "policy_id": policy_id,
            "amount": 50000,
            "holder_id": user_address,
        }

        # Setup: eligibility check fails
        mock_eligibility_validator.validate_claim_eligibility.return_value = (
            False,
            "Insufficient coverage",
            "REJECTED",
        )

        # Execute
        success, result = workflow_orchestrator.process_document(document_id, claim_id)

        # Verify: workflow failed at eligibility step
        assert success is False
        assert result["step"] == "eligibility"
        assert result["status"] == "REJECTED"
        mock_state_manager.update_claim_status.assert_called_with(claim_id, "REJECTED")


class TestBlockchainRecording:
    """Test blockchain recording in workflow"""

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        user_address=user_addresses(),
    )
    @settings(max_examples=50)
    def test_approved_claim_recorded_on_blockchain(
        self,
        workflow_orchestrator,
        mock_verification_orchestrator,
        mock_eligibility_validator,
        mock_blockchain_handler,
        mock_state_manager,
        document_id,
        claim_id,
        policy_id,
        user_address,
    ):
        """Test that approved claims are recorded on blockchain"""
        # Setup: all checks pass
        verification_result = {"verified": True, "authenticity_score": 0.95}
        mock_verification_orchestrator.verify_document.return_value = (True, verification_result)

        mock_state_manager.get_claim.return_value = {
            "id": claim_id,
            "policy_id": policy_id,
            "amount": 50000,
            "holder_id": user_address,
        }

        mock_eligibility_validator.validate_claim_eligibility.return_value = (
            True,
            "Eligible",
            "APPROVED",
        )

        mock_blockchain_handler.record_claim_decision.return_value = (True, "Recorded")

        # Execute
        success, result = workflow_orchestrator.process_document(document_id, claim_id)

        # Verify: blockchain recording called with correct parameters
        assert success is True
        mock_blockchain_handler.record_claim_decision.assert_called_once()
        call_args = mock_blockchain_handler.record_claim_decision.call_args
        assert call_args[1]["claim_id"] == claim_id
        assert call_args[1]["decision"] == "APPROVED"

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        policy_id=policy_ids(),
        user_address=user_addresses(),
    )
    @settings(max_examples=50)
    def test_blockchain_failure_returns_error(
        self,
        workflow_orchestrator,
        mock_verification_orchestrator,
        mock_eligibility_validator,
        mock_blockchain_handler,
        mock_state_manager,
        document_id,
        claim_id,
        policy_id,
        user_address,
    ):
        """Test that blockchain failures are handled"""
        # Setup: verification and eligibility pass, blockchain fails
        verification_result = {"verified": True, "authenticity_score": 0.95}
        mock_verification_orchestrator.verify_document.return_value = (True, verification_result)

        mock_state_manager.get_claim.return_value = {
            "id": claim_id,
            "policy_id": policy_id,
            "amount": 50000,
            "holder_id": user_address,
        }

        mock_eligibility_validator.validate_claim_eligibility.return_value = (
            True,
            "Eligible",
            "APPROVED",
        )

        mock_blockchain_handler.record_claim_decision.return_value = (
            False,
            "Blockchain unavailable",
        )

        # Execute
        success, result = workflow_orchestrator.process_document(document_id, claim_id)

        # Verify: workflow failed at blockchain step
        assert success is False
        assert result["step"] == "blockchain"
        assert result["status"] == "FAILED"
