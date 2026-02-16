"""
Storage service for document management
"""
import os
import aiofiles
from typing import Optional
from datetime import datetime
from loguru import logger
from app.config import settings


class StorageService:
    """Document storage service supporting multiple backends"""
    
    def __init__(self):
        self.storage_type = settings.STORAGE_TYPE
        self.storage_path = settings.STORAGE_PATH
        
    async def store_document(
        self,
        document_id: str,
        file_content: bytes,
        filename: str,
        mime_type: str
    ) -> str:
        """
        Store document based on configured storage type
        
        Args:
            document_id: Unique document identifier
            file_content: Raw file content
            filename: Original filename
            mime_type: MIME type of the file
            
        Returns:
            Storage URL or path
        """
        if self.storage_type == "local":
            return await self._store_local(document_id, file_content, filename)
        elif self.storage_type == "s3":
            return await self._store_s3(document_id, file_content, filename, mime_type)
        elif self.storage_type == "ipfs":
            return await self._store_ipfs(document_id, file_content, filename)
        else:
            raise ValueError(f"Unsupported storage type: {self.storage_type}")
    
    async def _store_local(self, document_id: str, file_content: bytes, filename: str) -> str:
        """Store document in local filesystem"""
        try:
            # Create directory structure
            date_path = datetime.utcnow().strftime("%Y/%m/%d")
            full_path = os.path.join(self.storage_path, "originals", date_path)
            os.makedirs(full_path, exist_ok=True)
            
            # Generate file path
            file_extension = os.path.splitext(filename)[1]
            stored_filename = f"{document_id}{file_extension}"
            file_path = os.path.join(full_path, stored_filename)
            
            # Convert to absolute path for reliable access
            abs_file_path = os.path.abspath(file_path)
            
            # Write file
            async with aiofiles.open(abs_file_path, 'wb') as f:
                await f.write(file_content)
            
            logger.info(f"Document stored locally: {abs_file_path}")
            return abs_file_path
            
        except Exception as e:
            logger.error(f"Error storing document locally: {e}")
            raise
    
    async def _store_s3(self, document_id: str, file_content: bytes, filename: str, mime_type: str) -> str:
        """Store document in AWS S3"""
        # TODO: Implement S3 storage
        # This would require boto3 and proper AWS credentials
        logger.warning("S3 storage not implemented yet, falling back to local storage")
        return await self._store_local(document_id, file_content, filename)
    
    async def _store_ipfs(self, document_id: str, file_content: bytes, filename: str) -> str:
        """Store document in IPFS"""
        # TODO: Implement IPFS storage
        # This would require ipfshttpclient or similar
        logger.warning("IPFS storage not implemented yet, falling back to local storage")
        return await self._store_local(document_id, file_content, filename)
    
    async def retrieve_document(self, storage_url: str) -> Optional[bytes]:
        """Retrieve document from storage"""
        if self.storage_type == "local":
            return await self._retrieve_local(storage_url)
        elif self.storage_type == "s3":
            return await self._retrieve_s3(storage_url)
        elif self.storage_type == "ipfs":
            return await self._retrieve_ipfs(storage_url)
        else:
            raise ValueError(f"Unsupported storage type: {self.storage_type}")
    
    async def _retrieve_local(self, file_path: str) -> Optional[bytes]:
        """Retrieve document from local filesystem"""
        try:
            if not os.path.exists(file_path):
                logger.error(f"File not found: {file_path}")
                return None
                
            async with aiofiles.open(file_path, 'rb') as f:
                content = await f.read()
            
            return content
            
        except Exception as e:
            logger.error(f"Error retrieving document: {e}")
            return None
    
    async def _retrieve_s3(self, s3_url: str) -> Optional[bytes]:
        """Retrieve document from S3"""
        # TODO: Implement S3 retrieval
        logger.warning("S3 retrieval not implemented yet")
        return None
    
    async def _retrieve_ipfs(self, ipfs_hash: str) -> Optional[bytes]:
        """Retrieve document from IPFS"""
        # TODO: Implement IPFS retrieval
        logger.warning("IPFS retrieval not implemented yet")
        return None
    
    async def delete_document(self, storage_url: str) -> bool:
        """Delete document from storage"""
        if self.storage_type == "local":
            return await self._delete_local(storage_url)
        elif self.storage_type == "s3":
            return await self._delete_s3(storage_url)
        elif self.storage_type == "ipfs":
            # IPFS is immutable, so we can't delete
            logger.info("IPFS documents cannot be deleted (immutable)")
            return True
        else:
            raise ValueError(f"Unsupported storage type: {self.storage_type}")
    
    async def _delete_local(self, file_path: str) -> bool:
        """Delete document from local filesystem"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Document deleted: {file_path}")
                return True
            else:
                logger.warning(f"File not found for deletion: {file_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return False
    
    async def _delete_s3(self, s3_url: str) -> bool:
        """Delete document from S3"""
        # TODO: Implement S3 deletion
        logger.warning("S3 deletion not implemented yet")
        return False


# Dependency injection
def get_storage_service() -> StorageService:
    """Get storage service instance"""
    return StorageService()