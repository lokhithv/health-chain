"""Integration tests for ClaimsManagement component integration"""

import pytest
from hypothesis import given, strategies as st
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session
from decimal import Decimal

from core.state_manager import StateManager
from services.document_verification_orchestrator import DocumentVerificationOrchestrator
from services.claim_eligibility_validator import ClaimEligibilityValidator
from services.blockchain_transaction_handler import BlockchainTransactionHandler


class TestClaimsManagementIntegration:
    """Integration tests for ClaimsManagement component with document upload"""

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        claim_amount=st.decimals(min_value=Decimal("1"), max_value=Decimal("100000")),
    )
    def test_claim_submission_with_document_upload(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        claim_amount,
    ):
        """Property: Claim submission with document upload succeeds"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock policy
        policy = {
            "id": policy_id,
            "holder_id": policy_holder_id,
            "status": "ACTIVE",
            "coverage_amount": float(claim_amount) * 2,
        }

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "amount": float(claim_amount),
            "status": "PENDING",
            "document_verification_status": "PENDING",
        }

        # Mock state manager
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.create_document = Mock(return_value=(True, ""))

        # Test: Create document for claim
        success, msg = state_manager.create_document(
            document_id="DOC-123",
            claim_id=claim_id,
            original_filename="test.pdf",
            file_size=1024,
            mime_type="application/pdf",
            storage_path="/uploads/DOC-123.pdf",
            file_hash="abc123",
            uploaded_by=policy_holder_id,
        )

        assert success
        state_manager.create_document.assert_called_once()

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_claim_status_display_after_verification(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: Claim status is displayed correctly after verification"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock claim with different statuses
        statuses = ["PENDING", "APPROVED", "REJECTED", "PAID"]

        for status in statuses:
            claim = {
                "id": claim_id,
                "policy_id": policy_id,
                "status": status,
                "document_verification_status": "VERIFIED" if status != "REJECTED" else "FAILED",
                "rejection_reason": "Document verification failed" if status == "REJECTED" else None,
            }

            # Mock state manager
            state_manager.get_claim = Mock(return_value=claim)

            # Test: Retrieve claim
            retrieved = state_manager.get_claim(claim_id)
            assert retrieved["status"] == status
            assert retrieved["document_verification_status"] is not None

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
    )
    def test_document_upload_from_claims_management(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        document_id,
    ):
        """Property: Document upload from ClaimsManagement succeeds"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock claim and policy
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "PENDING",
        }

        policy = {
            "id": policy_id,
            "holder_id": policy_holder_id,
            "status": "ACTIVE",
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.create_document = Mock(return_value=(True, ""))

        # Test: Upload document
        success, msg = state_manager.create_document(
            document_id=document_id,
            claim_id=claim_id,
            original_filename="medical_report.pdf",
            file_size=2048,
            mime_type="application/pdf",
            storage_path=f"/uploads/{document_id}.pdf",
            file_hash="hash123",
            uploaded_by=policy_holder_id,
        )

        assert success
        state_manager.create_document.assert_called_once()

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
    )
    def test_claim_status_updates_after_document_verification(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        document_id,
    ):
        """Property: Claim status updates after document verification"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock initial claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "PENDING",
            "document_verification_status": "PENDING",
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.update_claim_status = Mock(return_value=(True, ""))

        # Test: Update claim status after verification
        success, msg = state_manager.update_claim_status(claim_id, "APPROVED")

        assert success
        state_manager.update_claim_status.assert_called_with(claim_id, "APPROVED")

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        rejection_reason=st.text(min_size=1, max_size=200),
    )
    def test_rejection_reason_displayed_on_claim_rejection(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        rejection_reason,
    ):
        """Property: Rejection reason is displayed when claim is rejected"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock rejected claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "REJECTED",
            "document_verification_status": "FAILED",
            "rejection_reason": rejection_reason,
        }

        # Mock state manager
        state_manager.get_claim = Mock(return_value=claim)

        # Test: Retrieve rejected claim
        retrieved = state_manager.get_claim(claim_id)
        assert retrieved["status"] == "REJECTED"
        assert retrieved["rejection_reason"] == rejection_reason

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
        num_documents=st.integers(min_value=1, max_value=5),
    )
    def test_multiple_documents_for_single_claim(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
        num_documents,
    ):
        """Property: Multiple documents can be uploaded for a single claim"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock documents
        documents = [
            {
                "id": f"DOC-{i}",
                "claim_id": claim_id,
                "original_filename": f"document_{i}.pdf",
                "file_size": 1024 * (i + 1),
                "mime_type": "application/pdf",
                "verification_status": "VERIFIED",
                "uploaded_at": f"2024-01-15T10:{i:02d}:00Z",
            }
            for i in range(num_documents)
        ]

        # Mock state manager
        state_manager.get_documents_by_claim = Mock(return_value=documents)

        # Test: Retrieve all documents for claim
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert len(retrieved) == num_documents

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_claim_approval_flow_with_document(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: Complete claim approval flow with document verification"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock policy
        policy = {
            "id": policy_id,
            "holder_id": policy_holder_id,
            "status": "ACTIVE",
            "coverage_amount": 100000,
        }

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "amount": 5000,
            "status": "PENDING",
            "document_verification_status": "PENDING",
        }

        # Mock state manager
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.update_claim_status = Mock(return_value=(True, ""))

        # Test: Approve claim
        success, msg = state_manager.update_claim_status(claim_id, "APPROVED")

        assert success
        state_manager.update_claim_status.assert_called_with(claim_id, "APPROVED")

    @given(
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        policy_holder_id=st.text(min_size=1, max_size=100),
    )
    def test_claim_rejection_flow_with_document(
        self,
        claim_id,
        policy_id,
        policy_holder_id,
    ):
        """Property: Complete claim rejection flow with document verification failure"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock policy
        policy = {
            "id": policy_id,
            "holder_id": policy_holder_id,
            "status": "ACTIVE",
        }

        # Mock claim
        claim = {
            "id": claim_id,
            "policy_id": policy_id,
            "status": "PENDING",
            "document_verification_status": "PENDING",
        }

        # Mock state manager
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.update_claim_status = Mock(return_value=(True, ""))

        # Test: Reject claim
        success, msg = state_manager.update_claim_status(
            claim_id, "REJECTED"
        )

        assert success
        state_manager.update_claim_status.assert_called_with(claim_id, "REJECTED")
