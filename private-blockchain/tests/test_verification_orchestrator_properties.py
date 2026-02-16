"""Property-based tests for DocumentVerificationOrchestrator"""

import pytest
from hypothesis import given, strategies as st, settings
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
import json

from services.document_verification_orchestrator import DocumentVerificationOrchestrator
from services.document_verification_client import DocumentVerificationClient


# Strategies for generating test data

@st.composite
def document_ids(draw):
    """Generate valid document IDs"""
    return f"DOC-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def claim_ids(draw):
    """Generate valid claim IDs"""
    return f"CLM-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


@st.composite
def user_addresses(draw):
    """Generate valid Ethereum-like addresses"""
    return f"0x{draw(st.text(alphabet='0123456789abcdef', min_size=40, max_size=40))}"


@st.composite
def verification_results(draw):
    """Generate valid verification results"""
    return {
        "verified": draw(st.booleans()),
        "authenticity_score": draw(st.floats(min_value=0.0, max_value=1.0)),
        "ocr_text": draw(st.text(min_size=10, max_size=100)),
        "forensic_checks": {
            "metadata_valid": draw(st.booleans()),
            "no_tampering_detected": draw(st.booleans()),
        },
    }


@st.composite
def document_types(draw):
    """Generate valid document types"""
    return draw(st.sampled_from(["medical_record", "hospital_bill", "discharge_summary"]))


# Fixtures

@pytest.fixture
def mock_verification_client():
    """Create a mock verification client"""
    return Mock(spec=DocumentVerificationClient)


@pytest.fixture
def mock_state_manager():
    """Create a mock state manager"""
    return Mock()


@pytest.fixture
def orchestrator(mock_verification_client, mock_state_manager):
    """Create an orchestrator instance with mocks"""
    return DocumentVerificationOrchestrator(mock_verification_client, mock_state_manager)


# Property Tests

class TestVerificationStatusConsistency:
    """Property 3: Verification Status Consistency
    
    For any document, if verification succeeds, the document verification status 
    should be VERIFIED and the claim should proceed to eligibility validation. 
    If verification fails, the document status should be FAILED and the claim 
    should be REJECTED.
    
    Validates: Requirements 4.4, 4.5, 4.6, 4.7
    """

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
        verification_result=verification_results(),
    )
    @settings(max_examples=100)
    def test_successful_verification_updates_status_to_verified(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type, verification_result
    ):
        """Test that successful verification updates status to VERIFIED"""
        # Setup: verification succeeds
        verification_result["verified"] = True
        mock_verification_client.verify_document.return_value = verification_result
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute
        success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: status updated to VERIFIED
        assert success is True
        mock_state_manager.update_document_verification_status.assert_called()
        # Check that VERIFIED status was set
        calls = mock_state_manager.update_document_verification_status.call_args_list
        assert any("VERIFIED" in str(call) for call in calls)

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
        verification_result=verification_results(),
    )
    @settings(max_examples=100)
    def test_failed_verification_updates_status_to_failed(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type, verification_result
    ):
        """Test that failed verification updates status to FAILED"""
        # Setup: verification fails
        verification_result["verified"] = False
        mock_verification_client.verify_document.return_value = verification_result
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")
        mock_state_manager.update_claim_status.return_value = (True, "Rejected")

        # Execute
        success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: status updated to FAILED and claim rejected
        assert success is False
        mock_state_manager.update_document_verification_status.assert_called()
        mock_state_manager.update_claim_status.assert_called()
        # Check that claim was rejected
        calls = mock_state_manager.update_claim_status.call_args_list
        assert any("REJECTED" in str(call) for call in calls)

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_verification_result_stored_with_details(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that verification result details are stored"""
        # Setup
        verification_result = {
            "verified": True,
            "authenticity_score": 0.95,
            "ocr_text": "Sample OCR text",
            "forensic_checks": {"metadata_valid": True, "no_tampering_detected": True},
        }
        mock_verification_client.verify_document.return_value = verification_result
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute
        success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: result details stored
        assert success is True
        # Check that verification result was passed to update
        calls = mock_state_manager.update_document_verification_status.call_args_list
        assert len(calls) > 0
        # Last call should have verification result
        last_call = calls[-1]
        assert verification_result in last_call[0] or verification_result in last_call[1].values()


class TestErrorRecoveryConsistency:
    """Property 10: Error Recovery Consistency
    
    For any failed document verification, the system should retry up to 3 times 
    with exponential backoff, and if all retries fail, the claim should be marked 
    as FAILED_TO_PROCESS.
    
    Validates: Requirements 7.3, 7.6
    """

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_retry_logic_on_verification_failure(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that verification retries on failure"""
        # Setup: verification fails with exception
        mock_verification_client.verify_document.side_effect = Exception("Service error")
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute with patched sleep to avoid delays
        with patch("time.sleep"):
            success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: retried 3 times
        assert mock_verification_client.verify_document.call_count == 3
        assert success is False

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_exponential_backoff_timing(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that exponential backoff is applied"""
        # Setup
        mock_verification_client.verify_document.side_effect = Exception("Service error")
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute with mocked sleep
        sleep_times = []
        def mock_sleep(duration):
            sleep_times.append(duration)

        with patch("time.sleep", side_effect=mock_sleep):
            success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: exponential backoff (1, 2, 4 seconds)
        assert len(sleep_times) == 2  # 2 retries (3 attempts total)
        assert sleep_times[0] == 1  # First retry: 1 * 2^0 = 1
        assert sleep_times[1] == 2  # Second retry: 1 * 2^1 = 2

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_timeout_marks_as_pending(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that timeout marks document as VERIFICATION_PENDING"""
        # Setup: all retries fail
        mock_verification_client.verify_document.side_effect = Exception("Timeout")
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute
        with patch("time.sleep"):
            success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: marked as VERIFICATION_PENDING
        assert success is False
        assert "VERIFICATION_PENDING" in str(result) or "timeout" in str(result).lower()

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_successful_retry_after_failure(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that verification succeeds after retry"""
        # Setup: first call fails, second succeeds
        verification_result = {
            "verified": True,
            "authenticity_score": 0.95,
            "ocr_text": "Sample",
            "forensic_checks": {"metadata_valid": True, "no_tampering_detected": True},
        }
        mock_verification_client.verify_document.side_effect = [
            Exception("First attempt failed"),
            verification_result,
        ]
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute
        with patch("time.sleep"):
            success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: succeeded after retry
        assert success is True
        assert mock_verification_client.verify_document.call_count == 2


class TestVerificationOrchestrationFlow:
    """Additional tests for verification orchestration flow"""

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_document_not_found_returns_error(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that missing document returns error"""
        # Setup: document not found
        mock_state_manager.get_document.return_value = None

        # Execute
        success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: error returned
        assert success is False
        assert "not found" in str(result).lower()

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_status_update_failure_returns_error(
        self, orchestrator, mock_verification_client, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that status update failure returns error"""
        # Setup: status update fails
        mock_state_manager.get_document.return_value = {
            "id": document_id,
            "claim_id": claim_id,
            "verification_status": "PENDING",
        }
        mock_state_manager.update_document_verification_status.return_value = (False, "Database error")

        # Execute
        success, result = orchestrator.verify_document(document_id, document_type, claim_id)

        # Verify: error returned
        assert success is False
        assert "error" in str(result).lower()

    @given(
        document_id=document_ids(),
        claim_id=claim_ids(),
        document_type=document_types(),
    )
    @settings(max_examples=100)
    def test_mark_verification_pending_updates_status(
        self, orchestrator, mock_state_manager,
        document_id, claim_id, document_type
    ):
        """Test that mark_verification_pending updates status"""
        # Setup
        mock_state_manager.update_document_verification_status.return_value = (True, "Updated")

        # Execute
        success, msg = orchestrator.mark_verification_pending(document_id, claim_id)

        # Verify: status updated to VERIFICATION_PENDING
        assert success is True
        mock_state_manager.update_document_verification_status.assert_called_with(
            document_id, "VERIFICATION_PENDING"
        )
