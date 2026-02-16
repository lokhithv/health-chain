"""
MongoDB database connection and utilities
"""
from motor.motor_asyncio import AsyncIOMotorClient
from loguru import logger
from app.config import settings

# Global database client
db_client: AsyncIOMotorClient = None
db = None


async def connect_db():
    """Connect to MongoDB"""
    global db_client, db
    
    try:
        logger.info(f"Connecting to MongoDB: {settings.MONGODB_URI}")
        db_client = AsyncIOMotorClient(settings.MONGODB_URI)
        db = db_client[settings.MONGODB_DB_NAME]
        
        # Test connection
        await db_client.admin.command('ping')
        logger.info("MongoDB connected successfully")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.warning(f"Failed to connect to MongoDB: {e}")
        logger.warning("Service will continue without database functionality")


async def close_db():
    """Close MongoDB connection"""
    global db_client
    
    if db_client:
        db_client.close()
        logger.info("MongoDB connection closed")


def get_db():
    """Get database connection at runtime"""
    return db


async def create_indexes():
    """Create database indexes for performance"""
    try:
        # Documents collection
        await db.documents.create_index("document_id", unique=True)
        await db.documents.create_index("claim_id")
        await db.documents.create_index("patient_id")
        await db.documents.create_index("file_hash")
        await db.documents.create_index("status")
        await db.documents.create_index("uploaded_at")
        
        # Verification reports collection
        await db.verification_reports.create_index("document_id", unique=True)
        await db.verification_reports.create_index("verified_at")
        await db.verification_reports.create_index("risk_level")
        await db.verification_reports.create_index("decision")
        
        # Audit logs collection
        await db.audit_logs.create_index("document_id")
        await db.audit_logs.create_index("event_type")
        await db.audit_logs.create_index("timestamp")
        await db.audit_logs.create_index([("timestamp", -1)])  # Descending for recent logs
        
        # Duplicate hashes collection
        await db.duplicate_hashes.create_index("perceptual_hash")
        await db.duplicate_hashes.create_index("file_hash")
        
        logger.info("Database indexes created successfully")
        
    except Exception as e:
        logger.warning(f"Error creating indexes: {e}")
