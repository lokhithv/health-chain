"""
Security utilities for document processing
"""
import hashlib
from typing import Optional
from PIL import Image
from PIL.ExifTags import TAGS
import io
from loguru import logger


async def strip_exif(file_content: bytes, file_extension: str) -> bytes:
    """
    Strip EXIF metadata from image files
    
    Args:
        file_content: Raw image file content
        file_extension: File extension (jpg, jpeg, png)
        
    Returns:
        Image content without EXIF data
    """
    try:
        # Open image from bytes
        image = Image.open(io.BytesIO(file_content))
        
        # Create new image without EXIF data
        if hasattr(image, '_getexif'):
            # For JPEG files, create a new image without EXIF
            clean_image = Image.new(image.mode, image.size)
            clean_image.putdata(list(image.getdata()))
        else:
            # For other formats, just copy the image data
            clean_image = image.copy()
        
        # Save to bytes
        output_buffer = io.BytesIO()
        
        # Determine format for saving
        if file_extension.lower() in ['jpg', 'jpeg']:
            clean_image.save(output_buffer, format='JPEG', quality=95)
        elif file_extension.lower() == 'png':
            clean_image.save(output_buffer, format='PNG')
        else:
            # Fallback to original format
            clean_image.save(output_buffer, format=image.format)
        
        output_buffer.seek(0)
        cleaned_content = output_buffer.getvalue()
        
        logger.info(f"EXIF data stripped from {file_extension} file")
        return cleaned_content
        
    except Exception as e:
        logger.error(f"Error stripping EXIF data: {e}")
        # Return original content if processing fails
        return file_content


async def virus_scan(file_content: bytes) -> bool:
    """
    Basic virus scanning (placeholder implementation)
    
    In production, this should integrate with:
    - ClamAV
    - Windows Defender API
    - Cloud-based scanning services
    
    Args:
        file_content: Raw file content
        
    Returns:
        True if file is safe, False if suspicious
    """
    try:
        # Basic checks for suspicious patterns
        file_size = len(file_content)
        
        # Check for extremely large files (potential zip bombs)
        if file_size > 100 * 1024 * 1024:  # 100MB
            logger.warning("File size exceeds safe limits")
            return False
        
        # Check for suspicious file headers/signatures
        suspicious_signatures = [
            b'MZ',  # PE executable
            b'\x7fELF',  # ELF executable
            b'\xca\xfe\xba\xbe',  # Java class file
            b'PK\x03\x04',  # ZIP file (could contain executables)
        ]
        
        for signature in suspicious_signatures:
            if file_content.startswith(signature):
                logger.warning(f"Suspicious file signature detected: {signature}")
                return False
        
        # Check for embedded scripts in PDFs
        if file_content.startswith(b'%PDF'):
            suspicious_pdf_content = [
                b'/JavaScript',
                b'/JS',
                b'/OpenAction',
                b'/Launch'
            ]
            
            for pattern in suspicious_pdf_content:
                if pattern in file_content:
                    logger.warning(f"Suspicious PDF content detected: {pattern}")
                    return False
        
        logger.info("File passed basic virus scan")
        return True
        
    except Exception as e:
        logger.error(f"Error during virus scan: {e}")
        # Fail safe - reject file if scan fails
        return False


async def validate_file(file_content: bytes, filename: str, expected_mime: str) -> bool:
    """
    Validate file integrity and format
    
    Args:
        file_content: Raw file content
        filename: Original filename
        expected_mime: Expected MIME type
        
    Returns:
        True if file is valid, False otherwise
    """
    try:
        # Check if file is empty
        if not file_content:
            logger.error("File is empty")
            return False
        
        # Basic file header validation
        if expected_mime == 'application/pdf':
            if not file_content.startswith(b'%PDF'):
                logger.error("Invalid PDF header")
                return False
        
        elif expected_mime in ['image/jpeg', 'image/jpg']:
            if not (file_content.startswith(b'\xff\xd8\xff') and 
                   file_content.endswith(b'\xff\xd9')):
                logger.error("Invalid JPEG format")
                return False
        
        elif expected_mime == 'image/png':
            if not file_content.startswith(b'\x89PNG\r\n\x1a\n'):
                logger.error("Invalid PNG header")
                return False
        
        # Additional validation for images
        if expected_mime.startswith('image/'):
            try:
                image = Image.open(io.BytesIO(file_content))
                image.verify()  # Verify image integrity
                logger.info(f"Image validation passed: {image.format} {image.size}")
            except Exception as e:
                logger.error(f"Image validation failed: {e}")
                return False
        
        logger.info("File validation passed")
        return True
        
    except Exception as e:
        logger.error(f"Error during file validation: {e}")
        return False


def compute_file_hash(file_content: bytes, algorithm: str = 'sha256') -> str:
    """
    Compute cryptographic hash of file content
    
    Args:
        file_content: Raw file content
        algorithm: Hash algorithm (sha256, sha512, md5)
        
    Returns:
        Hexadecimal hash string
    """
    try:
        if algorithm == 'sha256':
            hash_obj = hashlib.sha256()
        elif algorithm == 'sha512':
            hash_obj = hashlib.sha512()
        elif algorithm == 'md5':
            hash_obj = hashlib.md5()
        else:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")
        
        hash_obj.update(file_content)
        return hash_obj.hexdigest()
        
    except Exception as e:
        logger.error(f"Error computing file hash: {e}")
        raise


def generate_document_id(file_hash: str, timestamp: Optional[str] = None) -> str:
    """
    Generate unique document ID
    
    Args:
        file_hash: SHA-256 hash of file content
        timestamp: Optional timestamp string
        
    Returns:
        Unique document identifier
    """
    from datetime import datetime
    
    if not timestamp:
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    
    # Use first 8 characters of hash for uniqueness
    hash_prefix = file_hash[:8]
    
    return f"DOC-{timestamp}-{hash_prefix}"