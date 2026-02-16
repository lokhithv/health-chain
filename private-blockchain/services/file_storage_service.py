"""File storage service for document management"""

import os
import hashlib
import logging
import shutil
from pathlib import Path
from typing import Tuple, Optional
from datetime import datetime

logger = logging.getLogger("healthchain")


class FileStorageService:
    """Manages file storage and retrieval for uploaded documents"""

    def __init__(self, storage_path: str = "uploads"):
        """
        Initialize file storage service

        Args:
            storage_path: Base path for storing files
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"FileStorageService initialized with storage path: {self.storage_path}")

    def store_file(self, file_content: bytes, document_id: str, original_filename: str) -> Tuple[bool, str, str]:
        """
        Store a file in the storage system

        Args:
            file_content: Binary content of the file
            document_id: Unique document ID
            original_filename: Original filename for reference

        Returns:
            Tuple of (success, storage_path, error_message)
        """
        try:
            # Extract file extension from original filename
            _, ext = os.path.splitext(original_filename)
            
            # Create storage filename using document ID
            storage_filename = f"{document_id}{ext}"
            storage_file_path = self.storage_path / storage_filename
            
            # Write file to storage
            with open(storage_file_path, 'wb') as f:
                f.write(file_content)
            
            # Set restricted permissions (readable only by application)
            os.chmod(storage_file_path, 0o600)
            
            logger.info(f"File stored successfully: {storage_file_path}")
            return True, str(storage_file_path), ""

        except Exception as e:
            logger.error(f"Failed to store file {document_id}: {e}")
            return False, "", f"Failed to store file: {str(e)}"

    def retrieve_file(self, storage_path: str) -> Tuple[bool, bytes, str]:
        """
        Retrieve a file from storage

        Args:
            storage_path: Path to the stored file

        Returns:
            Tuple of (success, file_content, error_message)
        """
        try:
            file_path = Path(storage_path)
            
            if not file_path.exists():
                return False, b"", f"File not found: {storage_path}"
            
            if not file_path.is_file():
                return False, b"", f"Path is not a file: {storage_path}"
            
            # Read file content
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            logger.info(f"File retrieved successfully: {storage_path}")
            return True, file_content, ""

        except Exception as e:
            logger.error(f"Failed to retrieve file {storage_path}: {e}")
            return False, b"", f"Failed to retrieve file: {str(e)}"

    def calculate_file_hash(self, file_content: bytes) -> str:
        """
        Calculate SHA-256 hash of file content

        Args:
            file_content: Binary content of the file

        Returns:
            SHA-256 hash as hexadecimal string
        """
        try:
            sha256_hash = hashlib.sha256()
            sha256_hash.update(file_content)
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.error(f"Failed to calculate file hash: {e}")
            return ""

    def validate_file_exists(self, storage_path: str) -> bool:
        """
        Validate that a file exists in storage

        Args:
            storage_path: Path to the file

        Returns:
            True if file exists, False otherwise
        """
        try:
            file_path = Path(storage_path)
            exists = file_path.exists() and file_path.is_file()
            
            if not exists:
                logger.warning(f"File does not exist: {storage_path}")
            
            return exists
        except Exception as e:
            logger.error(f"Error validating file existence: {e}")
            return False

    def validate_file_readable(self, storage_path: str) -> bool:
        """
        Validate that a file is readable

        Args:
            storage_path: Path to the file

        Returns:
            True if file is readable, False otherwise
        """
        try:
            file_path = Path(storage_path)
            
            if not file_path.exists():
                logger.warning(f"File does not exist: {storage_path}")
                return False
            
            # Try to read a small portion of the file
            with open(file_path, 'rb') as f:
                _ = f.read(1)
            
            return True
        except Exception as e:
            logger.error(f"File is not readable: {storage_path} - {e}")
            return False

    def validate_file_integrity(self, storage_path: str, expected_hash: str) -> Tuple[bool, str]:
        """
        Validate file integrity by comparing hash

        Args:
            storage_path: Path to the stored file
            expected_hash: Expected SHA-256 hash

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            success, file_content, error_msg = self.retrieve_file(storage_path)
            if not success:
                return False, error_msg

            actual_hash = self.calculate_file_hash(file_content)
            
            if actual_hash != expected_hash:
                logger.warning(
                    f"File integrity check failed for {storage_path}: "
                    f"expected {expected_hash}, got {actual_hash}"
                )
                return False, "File has been modified since upload"
            
            logger.info(f"File integrity validated: {storage_path}")
            return True, ""

        except Exception as e:
            logger.error(f"Error validating file integrity: {e}")
            return False, f"Failed to validate file integrity: {str(e)}"

    def delete_file(self, storage_path: str) -> Tuple[bool, str]:
        """
        Delete a file from storage

        Args:
            storage_path: Path to the file

        Returns:
            Tuple of (success, error_message)
        """
        try:
            file_path = Path(storage_path)
            
            if not file_path.exists():
                return False, f"File not found: {storage_path}"
            
            file_path.unlink()
            logger.info(f"File deleted successfully: {storage_path}")
            return True, ""

        except Exception as e:
            logger.error(f"Failed to delete file {storage_path}: {e}")
            return False, f"Failed to delete file: {str(e)}"

    def get_file_size(self, storage_path: str) -> Tuple[bool, int, str]:
        """
        Get the size of a stored file

        Args:
            storage_path: Path to the file

        Returns:
            Tuple of (success, file_size_bytes, error_message)
        """
        try:
            file_path = Path(storage_path)
            
            if not file_path.exists():
                return False, 0, f"File not found: {storage_path}"
            
            file_size = file_path.stat().st_size
            return True, file_size, ""

        except Exception as e:
            logger.error(f"Failed to get file size: {e}")
            return False, 0, f"Failed to get file size: {str(e)}"
