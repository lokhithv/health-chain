"""
Background verification worker
Processes documents from Redis queue and runs verification pipeline
"""
import asyncio
from datetime import datetime
from loguru import logger

from app.core.database import get_db
from app.core.redis_client import get_redis_client
from app.core.verification_pipeline import VerificationPipeline
from app.core.storage import StorageService
from app.models.schemas import VerificationStatus


class VerificationWorker:
    """Background worker for document verification"""
    
    def __init__(self):
        self.pipeline = VerificationPipeline()
        self.storage = StorageService()
        self.is_running = False
        self.queue_name = "verification_queue"
        self.batch_size = 2  # Process 2 documents at a time to avoid overload
        self.poll_interval = 5  # Check queue every 5 seconds
    
    async def start(self):
        """Start the background worker"""
        logger.info("🚀 Starting verification worker...")
        self.is_running = True
        
        try:
            while self.is_running:
                await self.process_batch()
                await asyncio.sleep(self.poll_interval)
        except Exception as e:
            logger.error(f"❌ Worker error: {e}")
            self.is_running = False
            raise
    
    async def stop(self):
        """Stop the background worker"""
        logger.info("🛑 Stopping verification worker...")
        self.is_running = False
    
    async def process_batch(self):
        """Process a batch of documents from the queue"""
        try:
            # Get cache manager
            cache = get_redis_client()
            if cache is None:
                logger.warning("⚠️ Cache manager not available, skipping batch processing")
                return
            
            for _ in range(self.batch_size):
                try:
                    # Get next document ID from queue (non-blocking)
                    document_id = await cache.rpop(self.queue_name)
                    
                    if not document_id:
                        # Queue is empty
                        break
                    
                    logger.info(f"📋 Processing document: {document_id}")
                    await self.process_document(document_id)
                    
                except Exception as e:
                    logger.error(f"❌ Error processing individual document: {e}")
                    continue
                
        except Exception as e:
            logger.error(f"❌ Batch processing error: {e}")
    
    async def process_document(self, document_id: str):
        """Process a single document"""
        try:
            # Fetch document from database
            document = await get_db().documents.find_one({"document_id": document_id})
            
            if not document:
                logger.warning(f"⚠️ Document not found: {document_id}")
                return
            
            # Update status to processing
            await get_db().documents.update_one(
                {"document_id": document_id},
                {"$set": {"status": VerificationStatus.PROCESSING.value}}
            )
            logger.info(f"📊 Updated status to PROCESSING for {document_id}")
            
            # Retrieve document file from storage
            storage_url = document.get("storage_url")
            file_hash = document.get("file_hash")
            
            if not storage_url:
                logger.error(f"❌ No storage URL for document: {document_id}")
                await self._mark_failed(document_id, "No storage URL")
                return
            
            file_content = await self.storage.retrieve_document(storage_url)
            
            if not file_content:
                logger.error(f"❌ Failed to retrieve file for: {document_id}")
                await self._mark_failed(document_id, "File retrieval failed")
                return
            
            # Run verification pipeline
            logger.info(f"🔍 Running verification pipeline for {document_id}")
            verification_report = await self.pipeline.verify_document(
                document_id=document_id,
                file_path=storage_url,
                file_hash=file_hash
            )
            
            # Extract confidence score (overall_risk)
            confidence_score = verification_report.scores.overall_risk
            
            logger.info(f"✅ Verification complete for {document_id}: "
                       f"Score={confidence_score:.2%}, "
                       f"Decision={verification_report.decision.value}, "
                       f"Risk={verification_report.risk_level.value}")
            
            # Update document with results
            update_data = {
                "status": verification_report.decision.value,
                "confidence_score": confidence_score,
                "risk_level": verification_report.risk_level.value,
                "verified_at": verification_report.verified_at,
                "verification_report": {
                    "reason_codes": verification_report.reason_codes,
                    "ocr_confidence": verification_report.scores.ocr_confidence,
                    "structure_score": verification_report.scores.structure_score,
                    "tamper_score": verification_report.scores.tamper_score,
                    "provider_score": verification_report.scores.provider_score,
                    "duplicate_score": verification_report.scores.duplicate_score,
                }
            }
            
            result = await get_db().documents.update_one(
                {"document_id": document_id},
                {"$set": update_data}
            )
            
            if result.modified_count > 0:
                logger.info(f"💾 Database updated for {document_id}")
            else:
                logger.warning(f"⚠️ No database changes for {document_id}")
            
        except Exception as e:
            logger.error(f"❌ Error processing document {document_id}: {e}")
            await self._mark_failed(document_id, str(e))
    
    async def _mark_failed(self, document_id: str, reason: str):
        """Mark a document as failed verification"""
        try:
            await get_db().documents.update_one(
                {"document_id": document_id},
                {
                    "$set": {
                        "status": VerificationStatus.REJECTED.value,
                        "confidence_score": 0.0,
                        "verified_at": datetime.utcnow(),
                        "error_reason": reason
                    }
                }
            )
            logger.warning(f"⚠️ Marked {document_id} as failed: {reason}")
        except Exception as e:
            logger.error(f"❌ Failed to mark document as failed: {e}")


# Global worker instance
_worker = None


async def get_verification_worker() -> VerificationWorker:
    """Get or create verification worker instance"""
    global _worker
    if _worker is None:
        _worker = VerificationWorker()
    return _worker