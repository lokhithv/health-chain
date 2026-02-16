"""File validation service for document uploads"""

import logging
import mimetypes
from typing import Tuple

logger = logging.getLogger("healthchain")


class FileValidationService:
    """Validates uploaded files for type, size, and format"""

    # Allowed file types
    ALLOWED_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png'}
    ALLOWED_MIME_TYPES = {
        'application/pdf',
        'image/jpeg',
        'image/png',
    }
    
    # Maximum file size: 5 MB
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5242880 bytes

    @staticmethod
    def validate_file_type(filename: str) -> Tuple[bool, str]:
        """
        Validate that file has an allowed type

        Args:
            filename: Name of the file

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Get file extension
            _, ext = filename.rsplit('.', 1) if '.' in filename else ('', '')
            ext = f".{ext.lower()}" if ext else ""
            
            if not ext:
                return False, "File has no extension"
            
            if ext not in FileValidationService.ALLOWED_EXTENSIONS:
                allowed = ', '.join(FileValidationService.ALLOWED_EXTENSIONS)
                return False, f"File type not allowed. Allowed types: {allowed}"
            
            return True, ""

        except Exception as e:
            logger.error(f"Error validating file type: {e}")
            return False, f"Error validating file type: {str(e)}"

    @staticmethod
    def validate_file_size(file_size: int) -> Tuple[bool, str]:
        """
        Validate that file size is within limits

        Args:
            file_size: Size of file in bytes

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            if file_size <= 0:
                return False, "File size must be greater than 0 bytes"
            
            if file_size > FileValidationService.MAX_FILE_SIZE:
                max_mb = FileValidationService.MAX_FILE_SIZE / (1024 * 1024)
                return False, f"File size exceeds {max_mb}MB limit"
            
            return True, ""

        except Exception as e:
            logger.error(f"Error validating file size: {e}")
            return False, f"Error validating file size: {str(e)}"

    @staticmethod
    def get_mime_type(filename: str) -> str:
        """
        Get MIME type for a file

        Args:
            filename: Name of the file

        Returns:
            MIME type string
        """
        try:
            mime_type, _ = mimetypes.guess_type(filename)
            
            if mime_type is None:
                # Default based on extension
                if filename.lower().endswith('.pdf'):
                    return 'application/pdf'
                elif filename.lower().endswith(('.jpg', '.jpeg')):
                    return 'image/jpeg'
                elif filename.lower().endswith('.png'):
                    return 'image/png'
                else:
                    return 'application/octet-stream'
            
            return mime_type

        except Exception as e:
            logger.error(f"Error getting MIME type: {e}")
            return 'application/octet-stream'

    @staticmethod
    def validate_file(filename: str, file_size: int) -> Tuple[bool, str]:
        """
        Perform complete file validation

        Args:
            filename: Name of the file
            file_size: Size of file in bytes

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Validate file type
            is_valid, error_msg = FileValidationService.validate_file_type(filename)
            if not is_valid:
                return False, error_msg
            
            # Validate file size
            is_valid, error_msg = FileValidationService.validate_file_size(file_size)
            if not is_valid:
                return False, error_msg
            
            return True, ""

        except Exception as e:
            logger.error(f"Error during file validation: {e}")
            return False, f"Error during file validation: {str(e)}"
