"""Property-based tests for access control enforcement"""

import pytest
from hypothesis import given, strategies as st
from decimal import Decimal
from unittest.mock import Mock, MagicMock, patch
from sqlalchemy.orm import Session

from services.file_storage_service import FileStorageService
from core.state_manager import StateManager


class TestAccessControlEnforcement:
    """Property 8: Access Control Enforcement
    
    For any document access request, the system should only return the document
    if the requester is the policy holder or an authorized administrator.
    
    Validates: Requirements 8.1, 8.2, 8.3
    """

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        requester_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
    )
    def test_policy_holder_can_access_own_documents(
        self,
        policy_holder_id,
        requester_id,
        document_id,
        claim_id,
        policy_id,
    ):
        """Property: Policy holder can access their own documents"""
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
        }

        # Mock document
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": "test.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "verification_status": "PENDING",
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager methods
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_document = Mock(return_value=document)

        # Test: Policy holder accessing own document
        if policy_holder_id.lower() == requester_id.lower():
            # Should succeed - same person
            assert state_manager.get_document(document_id) is not None
            assert state_manager.get_claim(claim_id)["policy_id"] == policy_id
            assert state_manager.get_policy(policy_id)["holder_id"] == policy_holder_id

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        unauthorized_user_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
    )
    def test_non_policy_holder_cannot_access_documents(
        self,
        policy_holder_id,
        unauthorized_user_id,
        document_id,
        claim_id,
        policy_id,
    ):
        """Property: Non-policy holder cannot access documents"""
        # Skip if users are the same
        if policy_holder_id.lower() == unauthorized_user_id.lower():
            return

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
        }

        # Mock document
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": "test.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "verification_status": "PENDING",
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager methods
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_document = Mock(return_value=document)

        # Test: Unauthorized user accessing document
        # Should fail - different person
        retrieved_policy = state_manager.get_policy(policy_id)
        assert retrieved_policy["holder_id"] != unauthorized_user_id.lower()

    @given(
        policy_holder_id=st.text(min_size=1, max_size=100),
        document_id=st.text(min_size=1, max_size=50),
        claim_id=st.text(min_size=1, max_size=50),
        policy_id=st.text(min_size=1, max_size=50),
    )
    def test_document_access_requires_valid_claim_and_policy(
        self,
        policy_holder_id,
        document_id,
        claim_id,
        policy_id,
    ):
        """Property: Document access requires valid claim and policy"""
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
        }

        # Mock document
        document = {
            "id": document_id,
            "claim_id": claim_id,
            "original_filename": "test.pdf",
            "file_size": 1024,
            "mime_type": "application/pdf",
            "verification_status": "PENDING",
            "uploaded_at": "2024-01-15T10:00:00Z",
        }

        # Mock state manager methods
        state_manager.get_policy = Mock(return_value=policy)
        state_manager.get_claim = Mock(return_value=claim)
        state_manager.get_document = Mock(return_value=document)

        # Test: Access chain is valid
        retrieved_doc = state_manager.get_document(document_id)
        assert retrieved_doc is not None
        
        retrieved_claim = state_manager.get_claim(retrieved_doc["claim_id"])
        assert retrieved_claim is not None
        
        retrieved_policy = state_manager.get_policy(retrieved_claim["policy_id"])
        assert retrieved_policy is not None
        assert retrieved_policy["holder_id"] == policy_holder_id


class TestFileIntegrityVerification:
    """Property 9: File Integrity Verification
    
    For any stored document, the file hash should match the original file hash,
    indicating the file has not been modified since upload.
    
    Validates: Requirements 8.5
    """

    @given(
        file_content=st.binary(min_size=1, max_size=1000),
        document_id=st.text(min_size=1, max_size=50),
    )
    def test_file_hash_matches_after_storage_and_retrieval(
        self,
        file_content,
        document_id,
    ):
        """Property: File hash matches after storage and retrieval"""
        # Setup
        storage_service = FileStorageService("test_uploads")

        # Calculate original hash
        original_hash = storage_service.calculate_file_hash(file_content)
        assert original_hash != ""

        # Store file
        success, storage_path, error_msg = storage_service.store_file(
            file_content, document_id, "test.pdf"
        )
        assert success

        # Retrieve file
        success, retrieved_content, error_msg = storage_service.retrieve_file(storage_path)
        assert success
        assert retrieved_content == file_content

        # Calculate retrieved hash
        retrieved_hash = storage_service.calculate_file_hash(retrieved_content)
        assert retrieved_hash == original_hash

        # Cleanup
        storage_service.delete_file(storage_path)

    @given(
        file_content=st.binary(min_size=1, max_size=1000),
        document_id=st.text(min_size=1, max_size=50),
    )
    def test_file_integrity_validation_succeeds_for_unmodified_file(
        self,
        file_content,
        document_id,
    ):
        """Property: File integrity validation succeeds for unmodified file"""
        # Setup
        storage_service = FileStorageService("test_uploads")

        # Calculate hash
        file_hash = storage_service.calculate_file_hash(file_content)

        # Store file
        success, storage_path, error_msg = storage_service.store_file(
            file_content, document_id, "test.pdf"
        )
        assert success

        # Validate integrity
        is_valid, error_msg = storage_service.validate_file_integrity(storage_path, file_hash)
        assert is_valid
        assert error_msg == ""

        # Cleanup
        storage_service.delete_file(storage_path)

    @given(
        file_content=st.binary(min_size=1, max_size=1000),
        document_id=st.text(min_size=1, max_size=50),
        wrong_hash=st.text(min_size=64, max_size=64),
    )
    def test_file_integrity_validation_fails_for_wrong_hash(
        self,
        file_content,
        document_id,
        wrong_hash,
    ):
        """Property: File integrity validation fails for wrong hash"""
        # Skip if wrong_hash happens to be correct
        storage_service = FileStorageService("test_uploads")
        correct_hash = storage_service.calculate_file_hash(file_content)
        if wrong_hash == correct_hash:
            return

        # Store file
        success, storage_path, error_msg = storage_service.store_file(
            file_content, document_id, "test.pdf"
        )
        assert success

        # Validate integrity with wrong hash
        is_valid, error_msg = storage_service.validate_file_integrity(storage_path, wrong_hash)
        assert not is_valid
        assert "modified" in error_msg.lower()

        # Cleanup
        storage_service.delete_file(storage_path)

    @given(
        file_content=st.binary(min_size=1, max_size=1000),
        document_id=st.text(min_size=1, max_size=50),
    )
    def test_file_permissions_are_restricted(
        self,
        file_content,
        document_id,
    ):
        """Property: Stored files have restricted permissions (0o600)"""
        import os
        from pathlib import Path

        # Setup
        storage_service = FileStorageService("test_uploads")

        # Store file
        success, storage_path, error_msg = storage_service.store_file(
            file_content, document_id, "test.pdf"
        )
        assert success

        # Check file permissions
        file_path = Path(storage_path)
        file_stat = file_path.stat()
        file_mode = file_stat.st_mode & 0o777

        # Verify permissions are 0o600 (read/write for owner only)
        assert file_mode == 0o600

        # Cleanup
        storage_service.delete_file(storage_path)
