"""Property-based tests for file storage and validation services"""

import pytest
import tempfile
import os
from hypothesis import given, strategies as st, settings
from pathlib import Path

from services.file_storage_service import FileStorageService
from services.file_validation_service import FileValidationService


# Strategies for generating test data

@st.composite
def valid_filenames(draw):
    """Generate valid filenames with allowed extensions"""
    name = draw(st.text(alphabet='abcdefghijklmnopqrstuvwxyz0123456789_', min_size=3, max_size=20))
    ext = draw(st.sampled_from(['.pdf', '.jpg', '.png']))
    return f"{name}{ext}"


@st.composite
def invalid_filenames(draw):
    """Generate invalid filenames with disallowed extensions"""
    name = draw(st.text(alphabet='abcdefghijklmnopqrstuvwxyz0123456789_', min_size=3, max_size=20))
    ext = draw(st.sampled_from(['.txt', '.doc', '.exe', '.zip', '.docx']))
    return f"{name}{ext}"


@st.composite
def file_contents(draw):
    """Generate random file contents"""
    return draw(st.binary(min_size=1, max_size=1000))


@st.composite
def document_ids(draw):
    """Generate valid document IDs"""
    return f"DOC-{draw(st.text(alphabet='0123456789abcdef', min_size=8, max_size=8))}"


class TestFileValidationService:
    """Property 1: File Upload Idempotence (partial)
    
    Validates: Requirements 1.2, 1.3
    """

    @given(valid_filenames())
    @settings(max_examples=100)
    def test_valid_file_type_acceptance(self, filename):
        """
        Property: Valid file types are always accepted
        
        For any valid filename, validation should succeed.
        """
        is_valid, error_msg = FileValidationService.validate_file_type(filename)
        assert is_valid, f"Valid file {filename} was rejected: {error_msg}"
        assert error_msg == ""

    @given(invalid_filenames())
    @settings(max_examples=100)
    def test_invalid_file_type_rejection(self, filename):
        """
        Property: Invalid file types are always rejected
        
        For any invalid filename, validation should fail.
        """
        is_valid, error_msg = FileValidationService.validate_file_type(filename)
        assert not is_valid, f"Invalid file {filename} was accepted"
        assert error_msg != ""

    @given(st.integers(min_value=1, max_value=5242880))
    @settings(max_examples=100)
    def test_valid_file_size_acceptance(self, file_size):
        """
        Property: Valid file sizes are always accepted
        
        For any file size within limits, validation should succeed.
        """
        is_valid, error_msg = FileValidationService.validate_file_size(file_size)
        assert is_valid, f"Valid file size {file_size} was rejected: {error_msg}"
        assert error_msg == ""

    @given(st.integers(min_value=5242881, max_value=10485760))
    @settings(max_examples=50)
    def test_oversized_file_rejection(self, file_size):
        """
        Property: Oversized files are always rejected
        
        For any file size exceeding limits, validation should fail.
        """
        is_valid, error_msg = FileValidationService.validate_file_size(file_size)
        assert not is_valid, f"Oversized file {file_size} was accepted"
        assert error_msg != ""

    @given(st.integers(max_value=0))
    @settings(max_examples=50)
    def test_zero_or_negative_file_size_rejection(self, file_size):
        """
        Property: Zero or negative file sizes are always rejected
        
        For any non-positive file size, validation should fail.
        """
        is_valid, error_msg = FileValidationService.validate_file_size(file_size)
        assert not is_valid, f"Invalid file size {file_size} was accepted"
        assert error_msg != ""

    @given(valid_filenames(), st.integers(min_value=1, max_value=5242880))
    @settings(max_examples=100)
    def test_complete_validation_success(self, filename, file_size):
        """
        Property: Valid filename and size always pass complete validation
        
        For any valid combination, complete validation should succeed.
        """
        is_valid, error_msg = FileValidationService.validate_file(filename, file_size)
        assert is_valid, f"Valid file {filename} ({file_size} bytes) was rejected: {error_msg}"
        assert error_msg == ""

    @given(invalid_filenames(), st.integers(min_value=1, max_value=5242880))
    @settings(max_examples=50)
    def test_complete_validation_failure_on_type(self, filename, file_size):
        """
        Property: Invalid filename always fails complete validation
        
        For any invalid filename, complete validation should fail.
        """
        is_valid, error_msg = FileValidationService.validate_file(filename, file_size)
        assert not is_valid, f"Invalid file {filename} was accepted"
        assert error_msg != ""

    @given(valid_filenames(), st.integers(min_value=5242881, max_value=10485760))
    @settings(max_examples=50)
    def test_complete_validation_failure_on_size(self, filename, file_size):
        """
        Property: Oversized file always fails complete validation
        
        For any oversized file, complete validation should fail.
        """
        is_valid, error_msg = FileValidationService.validate_file(filename, file_size)
        assert not is_valid, f"Oversized file {filename} was accepted"
        assert error_msg != ""

    @given(valid_filenames())
    @settings(max_examples=100)
    def test_mime_type_detection(self, filename):
        """
        Property: MIME type is always detected for valid files
        
        For any valid filename, MIME type should be detected.
        """
        mime_type = FileValidationService.get_mime_type(filename)
        assert mime_type is not None
        assert mime_type != ""
        assert mime_type in FileValidationService.ALLOWED_MIME_TYPES


class TestFileStorageService:
    """Property 2: Document Verification Round Trip
    Property 9: File Integrity Verification
    
    Validates: Requirements 2.4, 2.5, 8.5
    """

    @pytest.fixture
    def storage_service(self):
        """Create a temporary storage service"""
        with tempfile.TemporaryDirectory() as tmpdir:
            service = FileStorageService(tmpdir)
            yield service

    @given(file_contents(), document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_file_storage_and_retrieval(self, file_content, document_id, filename, storage_service):
        """
        Property: Files stored and retrieved match exactly (round-trip)
        
        For any file content, storing and retrieving should return identical content.
        
        Validates: Property 2 - Document Verification Round Trip
        """
        # Store file
        success, storage_path, error_msg = storage_service.store_file(
            file_content, document_id, filename
        )
        assert success, f"Failed to store file: {error_msg}"
        assert storage_path != ""
        
        # Retrieve file
        success, retrieved_content, error_msg = storage_service.retrieve_file(storage_path)
        assert success, f"Failed to retrieve file: {error_msg}"
        
        # Verify content matches
        assert retrieved_content == file_content, "Retrieved content does not match original"

    @given(file_contents(), document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_file_hash_consistency(self, file_content, document_id, filename, storage_service):
        """
        Property: File hash is consistent for same content
        
        For any file content, hash should be identical across multiple calculations.
        
        Validates: Property 9 - File Integrity Verification
        """
        # Calculate hash multiple times
        hash1 = storage_service.calculate_file_hash(file_content)
        hash2 = storage_service.calculate_file_hash(file_content)
        hash3 = storage_service.calculate_file_hash(file_content)
        
        # All hashes should be identical
        assert hash1 == hash2 == hash3
        assert hash1 != ""
        assert len(hash1) == 64  # SHA-256 produces 64 hex characters

    @given(file_contents(), document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_file_hash_changes_with_content(self, file_content, document_id, filename, storage_service):
        """
        Property: Different content produces different hashes
        
        For any two different file contents, hashes should differ.
        """
        hash1 = storage_service.calculate_file_hash(file_content)
        
        # Create different content
        modified_content = file_content + b"modified"
        hash2 = storage_service.calculate_file_hash(modified_content)
        
        # Hashes should be different
        assert hash1 != hash2

    @given(file_contents(), document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_file_existence_validation(self, file_content, document_id, filename, storage_service):
        """
        Property: File existence validation works correctly
        
        For any stored file, existence check should return True.
        """
        # Store file
        success, storage_path, _ = storage_service.store_file(
            file_content, document_id, filename
        )
        assert success
        
        # Check existence
        exists = storage_service.validate_file_exists(storage_path)
        assert exists, f"Stored file not found: {storage_path}"

    @given(document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_nonexistent_file_validation(self, document_id, filename, storage_service):
        """
        Property: Nonexistent files are correctly identified
        
        For any nonexistent path, existence check should return False.
        """
        fake_path = str(storage_service.storage_path / f"nonexistent_{document_id}.pdf")
        exists = storage_service.validate_file_exists(fake_path)
        assert not exists

    @given(file_contents(), document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_file_readability_validation(self, file_content, document_id, filename, storage_service):
        """
        Property: Stored files are always readable
        
        For any stored file, readability check should return True.
        """
        # Store file
        success, storage_path, _ = storage_service.store_file(
            file_content, document_id, filename
        )
        assert success
        
        # Check readability
        readable = storage_service.validate_file_readable(storage_path)
        assert readable, f"Stored file is not readable: {storage_path}"

    @given(file_contents(), document_ids(), valid_filenames())
    @settings(max_examples=100)
    def test_file_size_retrieval(self, file_content, document_id, filename, storage_service):
        """
        Property: Retrieved file size matches original content size
        
        For any stored file, size should match original content size.
        """
        # Store file
        success, storage_path, _ = storage_service.store_file(
            file_content, document_id, filename
        )
        assert success
        
        # Get file size
        success, file_size, _ = storage_service.get_file_size(storage_path)
        assert success
        assert file_size == len(file_content)
