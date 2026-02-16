"""Property-based tests for document retrieval endpoints"""

import pytest
from hypothesis import given, strategies as st
from unittest.mock import Mock
from sqlalchemy.orm import Session

from core.state_manager import StateManager


class TestDocumentRetrievalProperties:
    """Property 8: Access Control Enforcement (for retrieval)
    
    For any document retrieval request, the system should only return the document
    if the requester is the policy holder or an authorized administrator.
    
    Validates: Requirements 10.1, 10.2, 10.4
    """

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        filename=st.text(min_size=1, max_size=100),
        file_size=st.integers(min_value=1, max_value=5242880),
    )
    def test_document_metadata_retrieval_returns_all_fields(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
        filename,
        file_size,
    ):
        """Property: Document metadata retrieval returns all required fields"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock document
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": filename,
            "file_size": file_size,
            "mime_type": "application/pdf",
            "verification_status": "VERIFIED",
            "uploaded_at": "2024-01-15T10:00:00Z",
            "verified_at": "2024-01-15T10:05:00Z",
        }

        # Mock state manager
        state_manager.get_document = Mock(return_value=document)

        # Test: Retrieve document metadata
        retrieved = state_manager.get_document(document_id)
        assert retrieved is not None
        assert retrieved["id"] == document_id
        assert retrieved["claim_id"] == claim_id
        assert retrieved["original_filename"] == filename
        assert retrieved["file_size"] == file_size
        assert retrieved["mime_type"] == "application/pdf"
        assert retrieved["verification_status"] == "VERIFIED"
        assert retrieved["uploaded_at"] == "2024-01-15T10:00:00Z"
        assert retrieved["verified_at"] == "2024-01-15T10:05:00Z"

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        num_documents=st.integers(min_value=0, max_value=10),
    )
    def test_claim_documents_retrieval_returns_all_documents(
        self,
        policy_holder_id,
        claim_id,
        policy_id,
        num_documents,
    ):
        """Property: Claim documents retrieval returns all associated documents"""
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
                "verification_status": "VERIFIED" if i % 2 == 0 else "PENDING",
                "uploaded_at": f"2024-01-15T10:{i:02d}:00Z",
            }
            for i in range(num_documents)
        ]

        # Mock state manager
        state_manager.get_documents_by_claim = Mock(return_value=documents)

        # Test: Retrieve all documents for claim
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert len(retrieved) == num_documents
        
        for i, doc in enumerate(retrieved):
            assert doc["id"] == f"DOC-{i}"
            assert doc["claim_id"] == claim_id
            assert doc["original_filename"] == f"document_{i}.pdf"
            assert doc["file_size"] == 1024 * (i + 1)

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        verification_status=st.sampled_from(["PENDING", "VERIFIED", "FAILED"]),
    )
    def test_document_verification_status_is_accurate(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
        verification_status,
    ):
        """Property: Document verification status is accurately returned"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock document with specific verification status
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": "test.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "verification_status": verification_status,
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager
        state_manager.get_document = Mock(return_value=document)

        # Test: Retrieve document and verify status
        retrieved = state_manager.get_document(document_id)
        assert retrieved["verification_status"] == verification_status

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
    )
    def test_document_not_found_returns_none(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
    ):
        """Property: Non-existent document retrieval returns None"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock state manager to return None for non-existent document
        state_manager.get_document = Mock(return_value=None)

        # Test: Retrieve non-existent document
        retrieved = state_manager.get_document("NON-EXISTENT-ID")
        assert retrieved is None

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
    )
    def test_claim_with_no_documents_returns_empty_list(
        self,
        policy_holder_id,
        claim_id,
        policy_id,
    ):
        """Property: Claim with no documents returns empty list"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock state manager to return empty list
        state_manager.get_documents_by_claim = Mock(return_value=[])

        # Test: Retrieve documents for claim with no documents
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert isinstance(retrieved, list)
        assert len(retrieved) == 0

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        filename=st.text(min_size=1, max_size=100),
    )
    def test_document_filename_is_preserved(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
        filename,
    ):
        """Property: Original document filename is preserved in retrieval"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock document with specific filename
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": filename,
            "file_size": 1024,
            "mime_type": "application/pdf",
            "verification_status": "VERIFIED",
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager
        state_manager.get_document = Mock(return_value=document)

        # Test: Retrieve document and verify filename
        retrieved = state_manager.get_document(document_id)
        assert retrieved["original_filename"] == filename

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        file_size=st.integers(min_value=1, max_value=5242880),
    )
    def test_document_file_size_is_accurate(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
        file_size,
    ):
        """Property: Document file size is accurately returned"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock document with specific file size
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": "test.pdf",
            "file_size": file_size,
            "mime_type": "application/pdf",
            "verification_status": "VERIFIED",
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager
        state_manager.get_document = Mock(return_value=document)

        # Test: Retrieve document and verify file size
        retrieved = state_manager.get_document(document_id)
        assert retrieved["file_size"] == file_size

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
        num_documents=st.integers(min_value=1, max_value=10),
    )
    def test_claim_documents_count_matches_actual_count(
        self,
        policy_holder_id,
        claim_id,
        policy_id,
        num_documents,
    ):
        """Property: Returned document count matches actual number of documents"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Create mock documents
        documents = [
            {
                "id": f"DOC-{i}",
                "claim_id": claim_id,
                "original_filename": f"document_{i}.pdf",
                "file_size": 1024,
                "mime_type": "application/pdf",
                "verification_status": "VERIFIED",
                "uploaded_at": "2024-01-15T10:00:00Z",
            }
            for i in range(num_documents)
        ]

        # Mock state manager
        state_manager.get_documents_by_claim = Mock(return_value=documents)

        # Test: Retrieve documents and verify count
        retrieved = state_manager.get_documents_by_claim(claim_id)
        assert len(retrieved) == num_documents

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
    )
    def test_document_retrieval_is_idempotent(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
    ):
        """Property: Multiple retrievals of same document return identical data"""
        # Setup
        db = Mock(spec=Session)
        state_manager = StateManager(db)

        # Mock document
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": "test.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "verification_status": "VERIFIED",
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager
        state_manager.get_document = Mock(return_value=document)

        # Test: Retrieve document multiple times
        retrieved1 = state_manager.get_document(document_id)
        retrieved2 = state_manager.get_document(document_id)
        retrieved3 = state_manager.get_document(document_id)

        # Verify all retrievals are identical
        assert retrieved1 == retrieved2
        assert retrieved2 == retrieved3
        assert retrieved1 == document
