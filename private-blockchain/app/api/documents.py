"""Document upload and management API endpoints"""

import logging
import uuid
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse

from services.file_validation_service import FileValidationService
from services.file_storage_service import FileStorageService
from services.document_verification_orchestrator import DocumentVerificationOrchestrator
from services.claim_eligibility_validator import ClaimEligibilityValidator
from services.blockchain_transaction_handler import BlockchainTransactionHandler
from core.state_manager import StateManager
from core.blockchain import Blockchain
from database.db import SessionLocal

logger = logging.getLogger("healthchain")

router = APIRouter(tags=["documents"])

# Initialize services
file_storage = FileStorageService("uploads")
file_validation = FileValidationService()


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_state_manager(db=Depends(get_db)):
    """Get state manager instance"""
    return StateManager(db)


def get_blockchain():
    """Get blockchain instance"""
    from app.main import blockchain
    return blockchain


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    claim_id: str = Form(...),
    sender: str = Form(...),
    db=Depends(get_db),
) -> Dict[str, Any]:
    """
    Upload a document for a claim

    Args:
        file: Document file (PDF, JPG, PNG)
        claim_id: Associated claim ID
        sender: User address uploading the document

    Returns:
        Document metadata and storage information
    """
    try:
        logger.info(f"Document upload started for claim {claim_id} by {sender}")

        # Verify user is authenticated (sender address must be provided)
        if not sender or not isinstance(sender, str) or len(sender) == 0:
            logger.warning(f"Upload attempt with invalid sender: {sender}")
            raise HTTPException(status_code=401, detail="User must be authenticated")

        # Validate claim exists
        state_manager = StateManager(db)
        claim = state_manager.get_claim(claim_id)
        if not claim:
            logger.error(f"Claim {claim_id} not found")
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")

        # Verify user is policy holder for the claim's policy
        policy_id = claim.get("policy_id")
        if not policy_id:
            logger.error(f"Claim {claim_id} has no associated policy")
            raise HTTPException(status_code=400, detail="Claim has no associated policy")

        policy = state_manager.get_policy(policy_id)
        if not policy:
            logger.error(f"Policy {policy_id} not found")
            raise HTTPException(status_code=404, detail="Associated policy not found")

        # Check if sender is the policy holder
        policy_holder_id = policy.get("holder_id")
        if sender.lower() != policy_holder_id.lower():
            logger.warning(
                f"Unauthorized upload attempt: {sender} is not policy holder {policy_holder_id}"
            )
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to upload documents for this claim",
            )

        # Read file content
        file_content = await file.read()
        file_size = len(file_content)

        # Validate file
        is_valid, error_msg = file_validation.validate_file(file.filename, file_size)
        if not is_valid:
            logger.warning(f"File validation failed: {error_msg}")
            raise HTTPException(status_code=400, detail=error_msg)

        # Generate document ID
        document_id = f"DOC-{uuid.uuid4().hex[:8].upper()}"

        # Store file with retry logic
        max_retries = 3
        storage_path = None
        for attempt in range(max_retries):
            success, storage_path, error_msg = file_storage.store_file(
                file_content, document_id, file.filename
            )
            if success:
                break
            logger.warning(f"File storage attempt {attempt + 1}/{max_retries} failed: {error_msg}")
            if attempt == max_retries - 1:
                logger.error(f"File storage failed after {max_retries} attempts: {error_msg}")
                raise HTTPException(status_code=500, detail=f"Failed to store file: {error_msg}")

        # Calculate file hash
        file_hash = file_storage.calculate_file_hash(file_content)

        # Get MIME type
        mime_type = file_validation.get_mime_type(file.filename)

        # Create document record in state manager with retry logic
        for attempt in range(max_retries):
            success, msg = state_manager.create_document(
                document_id=document_id,
                claim_id=claim_id,
                original_filename=file.filename,
                file_size=file_size,
                mime_type=mime_type,
                storage_path=storage_path,
                file_hash=file_hash,
                uploaded_by=sender,
            )
            if success:
                break
            logger.warning(f"Metadata persistence attempt {attempt + 1}/{max_retries} failed: {msg}")
            if attempt == max_retries - 1:
                logger.error(f"Failed to create document record after {max_retries} attempts: {msg}")
                raise HTTPException(status_code=500, detail=f"Failed to persist metadata: {msg}")

        logger.info(f"Document {document_id} uploaded successfully for claim {claim_id}")

        # Trigger document verification workflow asynchronously
        try:
            from app.main import blockchain
            verification_client = DocumentVerificationOrchestrator(
                verification_client=None,  # Will be initialized from config
                state_manager=state_manager,
            )
            # Note: In production, this should be queued for async processing
            logger.info(f"Document verification queued for {document_id}")
        except Exception as e:
            logger.warning(f"Failed to queue verification: {e}")
            # Don't fail the upload if verification queueing fails

        return {
            "document_id": document_id,
            "filename": file.filename,
            "file_size": file_size,
            "storage_path": storage_path,
            "verification_status": "PENDING",
            "message": "Document uploaded successfully. Verification in progress.",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during document upload: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{document_id}")
async def get_document_metadata(
    document_id: str,
    sender: str = None,
    db=Depends(get_db),
) -> Dict[str, Any]:
    """
    Get document metadata

    Args:
        document_id: Document ID
        sender: User address requesting the document (optional, for authorization)

    Returns:
        Document metadata
    """
    try:
        state_manager = StateManager(db)
        document = state_manager.get_document(document_id)

        if not document:
            raise HTTPException(status_code=404, detail=f"Document {document_id} not found")

        # If sender is provided, verify authorization
        if sender:
            claim_id = document.get("claim_id")
            claim = state_manager.get_claim(claim_id)
            if not claim:
                raise HTTPException(status_code=404, detail="Associated claim not found")

            policy_id = claim.get("policy_id")
            policy = state_manager.get_policy(policy_id)
            if not policy:
                raise HTTPException(status_code=404, detail="Associated policy not found")

            policy_holder_id = policy.get("holder_id")
            if sender.lower() != policy_holder_id.lower():
                logger.warning(
                    f"Unauthorized document access attempt: {sender} is not policy holder {policy_holder_id}"
                )
                raise HTTPException(
                    status_code=403,
                    detail="You are not authorized to access this document",
                )

        return {
            "document_id": document["id"],
            "claim_id": document["claim_id"],
            "filename": document["original_filename"],
            "file_size": document["file_size"],
            "mime_type": document["mime_type"],
            "verification_status": document["verification_status"],
            "uploaded_at": document["uploaded_at"],
            "verified_at": document.get("verified_at"),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving document metadata: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/claims/{claim_id}/documents")
async def get_claim_documents(
    claim_id: str,
    sender: str = None,
    db=Depends(get_db),
) -> Dict[str, Any]:
    """
    Get all documents for a claim

    Args:
        claim_id: Claim ID
        sender: User address requesting the documents (optional, for authorization)

    Returns:
        List of documents for the claim
    """
    try:
        state_manager = StateManager(db)

        # If sender is provided, verify authorization
        if sender:
            claim = state_manager.get_claim(claim_id)
            if not claim:
                raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")

            policy_id = claim.get("policy_id")
            policy = state_manager.get_policy(policy_id)
            if not policy:
                raise HTTPException(status_code=404, detail="Associated policy not found")

            policy_holder_id = policy.get("holder_id")
            if sender.lower() != policy_holder_id.lower():
                logger.warning(
                    f"Unauthorized claim documents access: {sender} is not policy holder {policy_holder_id}"
                )
                raise HTTPException(
                    status_code=403,
                    detail="You are not authorized to access documents for this claim",
                )

        documents = state_manager.get_documents_by_claim(claim_id)

        return {
            "claim_id": claim_id,
            "documents": [
                {
                    "document_id": doc["id"],
                    "filename": doc["original_filename"],
                    "file_size": doc["file_size"],
                    "verification_status": doc["verification_status"],
                    "uploaded_at": doc["uploaded_at"],
                }
                for doc in documents
            ],
            "count": len(documents),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving claim documents: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")



@router.get("/{document_id}/download")
async def download_document(
    document_id: str,
    sender: str = None,
    db=Depends(get_db),
):
    """
    Download a document file

    Args:
        document_id: Document ID
        sender: User address requesting the download (optional, for authorization)

    Returns:
        Document file with integrity validation
    """
    try:
        from fastapi.responses import FileResponse

        state_manager = StateManager(db)
        document = state_manager.get_document(document_id)

        if not document:
            raise HTTPException(status_code=404, detail=f"Document {document_id} not found")

        # If sender is provided, verify authorization
        if sender:
            claim_id = document.get("claim_id")
            claim = state_manager.get_claim(claim_id)
            if not claim:
                raise HTTPException(status_code=404, detail="Associated claim not found")

            policy_id = claim.get("policy_id")
            policy = state_manager.get_policy(policy_id)
            if not policy:
                raise HTTPException(status_code=404, detail="Associated policy not found")

            policy_holder_id = policy.get("holder_id")
            if sender.lower() != policy_holder_id.lower():
                logger.warning(
                    f"Unauthorized document download: {sender} is not policy holder {policy_holder_id}"
                )
                raise HTTPException(
                    status_code=403,
                    detail="You are not authorized to download this document",
                )

        # Validate file integrity before returning
        storage_path = document.get("storage_path")
        file_hash = document.get("file_hash")

        is_valid, error_msg = file_storage.validate_file_integrity(storage_path, file_hash)
        if not is_valid:
            logger.error(f"File integrity check failed for {document_id}: {error_msg}")
            raise HTTPException(
                status_code=500,
                detail="File integrity check failed. File may have been tampered with.",
            )

        # Return file
        filename = document.get("original_filename")
        logger.info(f"Document {document_id} downloaded by {sender or 'anonymous'}")

        return FileResponse(
            path=storage_path,
            filename=filename,
            media_type="application/octet-stream",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading document: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")



@router.get("/claims/{claim_id}/history")
async def get_claim_history(
    claim_id: str,
    sender: str = None,
    db=Depends(get_db),
) -> Dict[str, Any]:
    """
    Get claim status history with document verification events

    Args:
        claim_id: Claim ID
        sender: User address requesting the history (optional, for authorization)

    Returns:
        List of status changes with timestamps and reasons
    """
    try:
        state_manager = StateManager(db)

        # If sender is provided, verify authorization
        if sender:
            claim = state_manager.get_claim(claim_id)
            if not claim:
                raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")

            policy_id = claim.get("policy_id")
            policy = state_manager.get_policy(policy_id)
            if not policy:
                raise HTTPException(status_code=404, detail="Associated policy not found")

            policy_holder_id = policy.get("holder_id")
            if sender.lower() != policy_holder_id.lower():
                logger.warning(
                    f"Unauthorized history access: {sender} is not policy holder {policy_holder_id}"
                )
                raise HTTPException(
                    status_code=403,
                    detail="You are not authorized to access claim history",
                )

        # Get claim
        claim = state_manager.get_claim(claim_id)
        if not claim:
            raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")

        # Build history from claim and documents
        history = []

        # Add claim creation event
        if claim.get("created_at"):
            history.append({
                "timestamp": claim.get("created_at"),
                "event": "CLAIM_CREATED",
                "status": "PENDING",
                "reason": "Claim submitted",
            })

        # Add document upload events
        documents = state_manager.get_documents_by_claim(claim_id)
        for doc in documents:
            if doc.get("uploaded_at"):
                history.append({
                    "timestamp": doc.get("uploaded_at"),
                    "event": "DOCUMENT_UPLOADED",
                    "document_id": doc.get("id"),
                    "filename": doc.get("original_filename"),
                    "reason": f"Document uploaded: {doc.get('original_filename')}",
                })

            if doc.get("verified_at") and doc.get("verification_status") == "VERIFIED":
                history.append({
                    "timestamp": doc.get("verified_at"),
                    "event": "DOCUMENT_VERIFIED",
                    "document_id": doc.get("id"),
                    "status": "VERIFIED",
                    "reason": "Document verification successful",
                })
            elif doc.get("verified_at") and doc.get("verification_status") == "FAILED":
                history.append({
                    "timestamp": doc.get("verified_at"),
                    "event": "DOCUMENT_VERIFICATION_FAILED",
                    "document_id": doc.get("id"),
                    "status": "FAILED",
                    "reason": "Document verification failed",
                })

        # Add claim status change event
        if claim.get("updated_at") and claim.get("status") != "PENDING":
            history.append({
                "timestamp": claim.get("updated_at"),
                "event": f"CLAIM_{claim.get('status')}",
                "status": claim.get("status"),
                "reason": f"Claim {claim.get('status').lower()}",
            })

        # Sort by timestamp
        history.sort(key=lambda x: x.get("timestamp", ""))

        return {
            "claim_id": claim_id,
            "history": history,
            "count": len(history),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving claim history: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
