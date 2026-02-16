"""
Document verification API endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from loguru import logger
from typing import Optional

router = APIRouter()


@router.get("/documents")
async def get_patient_documents(
    patient_id: str = Query(...),
    limit: Optional[int] = Query(10, ge=1, le=100)
):
    """Get recent documents for a patient"""
    from app.core.database import get_db
    
    try:
        logger.info(f"Fetching documents for patient: {patient_id}")
        
        # Find documents for this patient, sorted by upload date (newest first)
        cursor = get_db().documents.find({"patient_id": patient_id}).sort("uploaded_at", -1).limit(limit)
        documents = []
        
        async for doc in cursor:
            # Convert MongoDB ObjectId to string for JSON serialization
            doc['_id'] = str(doc['_id'])
            documents.append({
                "document_id": doc.get("document_id"),
                "filename": doc.get("filename"),
                "document_type": doc.get("document_type"),
                "status": doc.get("status", "submitted"),
                "confidence_score": doc.get("confidence_score", 0),
                "uploaded_at": doc.get("uploaded_at"),
                "verified_at": doc.get("verified_at"),
                "risk_level": doc.get("risk_level")
            })
        
        logger.info(f"Found {len(documents)} documents for patient {patient_id}")
        return {"documents": documents, "count": len(documents)}
        
    except Exception as e:
        logger.error(f"Error fetching documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{document_id}")
async def get_verification_status(document_id: str):
    """Get verification status for a document"""
    from app.core.database import get_db
    
    try:
        logger.info(f"Getting verification status for document: {document_id}")
        
        document = await get_db().documents.find_one({"document_id": document_id})
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "document_id": document_id,
            "status": document.get("status", "submitted"),
            "confidence_score": document.get("confidence_score", 0),
            "uploaded_at": document.get("uploaded_at"),
            "verified_at": document.get("verified_at"),
            "risk_level": document.get("risk_level")
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting verification status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start/{document_id}")
async def start_verification(document_id: str):
    """Start verification process for a document"""
    from app.core.database import get_db
    from datetime import datetime
    
    try:
        logger.info(f"Starting verification for document: {document_id}")
        
        # Update document status
        result = await get_db().documents.update_one(
            {"document_id": document_id},
            {
                "$set": {
                    "status": "processing",
                    "verification_started_at": datetime.utcnow()
                }
            }
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "document_id": document_id,
            "status": "processing",
            "message": "Verification process initiated"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting verification: {e}")
        raise HTTPException(status_code=500, detail=str(e))