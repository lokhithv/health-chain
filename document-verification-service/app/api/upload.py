"""
Document upload API endpoints
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import Optional
import hashlib
import mimetypes
from datetime import datetime
from loguru import logger

from app.models.schemas import (
    DocumentType,
    DocumentUploadResponse,
    VerificationStatus
)
from app.core.storage import StorageService, get_storage_service
from app.core.security import strip_exif, virus_scan, validate_file
from app.config import settings
from app.core.health_data_registry import register_health_record

router = APIRouter()


def compute_file_hash(file_content: bytes) -> str:
    """Compute SHA-256 hash of file"""
    return hashlib.sha256(file_content).hexdigest()


@router.post("/document", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    claim_id: str = Form(...),
    document_type: str = Form(...),
    patient_id: str = Form(...),
    patient_wallet: Optional[str] = Form(None),
    consent_given: bool = Form(...),
    storage_service: StorageService = Depends(get_storage_service)
):
    """
    Upload medical document for verification
    
    Steps:
    1. Validate file type and size
    2. Strip EXIF metadata
    3. Virus scan
    4. Compute SHA-256 hash
    5. Encrypt and store
    6. Return document ID and hash
    """
    
    try:
        # Check consent
        if not consent_given:
            raise HTTPException(
                status_code=400,
                detail="User consent required for document processing"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Validate file size
        file_size_mb = len(file_content) / (1024 * 1024)
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=413,
                detail=f"File size exceeds maximum allowed ({settings.MAX_FILE_SIZE_MB}MB)"
            )
        
        # Validate file type
        file_ext = file.filename.split('.')[-1].lower()
        if file_ext not in settings.allowed_extensions_list:
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed: {', '.join(settings.allowed_extensions_list)}"
            )
        
        # Detect MIME type from filename
        mime_type, _ = mimetypes.guess_type(file.filename)
        if not mime_type:
            # Fallback based on extension
            ext_to_mime = {
                'pdf': 'application/pdf',
                'jpg': 'image/jpeg',
                'jpeg': 'image/jpeg',
                'png': 'image/png'
            }
            mime_type = ext_to_mime.get(file_ext, 'application/octet-stream')
        
        # Validate MIME type matches extension
        valid_mimes = {
            'pdf': 'application/pdf',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png'
        }
        
        if mime_type != valid_mimes.get(file_ext):
            raise HTTPException(
                status_code=400,
                detail=f"File content doesn't match extension. Detected: {mime_type}"
            )
        
        # Virus scan
        logger.info(f"Scanning file for viruses: {file.filename}")
        is_safe = await virus_scan(file_content)
        if not is_safe:
            raise HTTPException(
                status_code=400,
                detail="File failed virus scan"
            )
        
        # Strip EXIF metadata for images
        if file_ext in ['jpg', 'jpeg', 'png']:
            logger.info("Stripping EXIF metadata")
            file_content = await strip_exif(file_content, file_ext)
        
        # Compute file hash
        file_hash = compute_file_hash(file_content)
        logger.info(f"File hash: {file_hash}")
        
        # Generate document ID
        document_id = f"DOC-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{file_hash[:8]}"
        
        # Store document
        storage_url = await storage_service.store_document(
            document_id=document_id,
            file_content=file_content,
            filename=file.filename,
            mime_type=mime_type
        )

        # Optional: Anchor health record hash on-chain for integrity + insurer verification
        onchain_tx_hash = None
        try:
            if patient_wallet:
                onchain_tx_hash = register_health_record(
                    record_id=document_id,
                    patient_address=patient_wallet,
                    file_hash_hex=file_hash,
                    uri=storage_url,
                    record_type=document_type,
                )
        except Exception as e:
            # Do not fail upload if anchoring fails; keep it best-effort
            logger.warning(f"Blockchain anchoring skipped/failed for {document_id}: {e}")
        
        # Create database record
        doc_record = {
            "document_id": document_id,
            "claim_id": claim_id,
            "document_type": document_type,
            "patient_id": patient_id,
            "patient_wallet": patient_wallet,
            "file_hash": file_hash,
            "filename": file.filename,
            "mime_type": mime_type,
            "file_size": len(file_content),
            "storage_url": storage_url,
            "health_record": {
                "registry": "HealthDataRegistry",
                "record_id": document_id,
                "anchored": bool(onchain_tx_hash),
                "tx_hash": onchain_tx_hash,
            },
            "status": VerificationStatus.SUBMITTED.value,
            "uploaded_at": datetime.utcnow(),
            "consent_given": consent_given,
            "metadata": {
                "original_filename": file.filename,
                "upload_ip": None  # Add from request context
            }
        }
        
        # Save to database
        from app.core.database import get_db
        await get_db().documents.insert_one(doc_record)
        
        # Queue for verification
        from app.core.redis_client import get_redis_client
        redis = get_redis_client()
        if redis:
            await redis.lpush("verification_queue", document_id)
        
        logger.info(f"Document uploaded successfully: {document_id}")
        
        return DocumentUploadResponse(
            document_id=document_id,
            file_hash=file_hash,
            storage_url=storage_url if settings.STORAGE_TYPE != "local" else None,
            status=VerificationStatus.SUBMITTED,
            uploaded_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/document/{document_id}/status")
async def get_document_status(document_id: str):
    """Get document verification status"""
    from app.core.database import db
    
    document = await db.documents.find_one({"document_id": document_id})
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "document_id": document_id,
        "status": document["status"],
        "uploaded_at": document["uploaded_at"],
        "verified_at": document.get("verified_at"),
        "risk_level": document.get("risk_level")
    }


@router.delete("/document/{document_id}")
async def delete_document(document_id: str):
    """Delete document (soft delete with retention policy)"""
    from app.core.database import get_db
    
    result = await get_db().documents.update_one(
        {"document_id": document_id},
        {
            "$set": {
                "deleted_at": datetime.utcnow(),
                "status": "deleted"
            }
        }
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {"message": "Document marked for deletion", "document_id": document_id}
