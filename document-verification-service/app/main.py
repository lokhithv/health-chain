"""
Main FastAPI application for document verification service
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from loguru import logger
import time

from app.config import settings, setup_directories
from app.api import upload, verification, review, audit, healthdata
from app.core.database import connect_db, close_db
from app.core.redis_client import connect_redis, close_redis
from app.core.verification_worker import get_verification_worker
import asyncio


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}")
    setup_directories()
    await connect_db()
    await connect_redis()
    
    # Start background verification worker
    worker = await get_verification_worker()
    worker_task = asyncio.create_task(worker.start())
    logger.info("🚀 Verification worker started in background")
    
    logger.info("Service started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down service...")
    worker = await get_verification_worker()
    await worker.stop()
    worker_task.cancel()
    try:
        await worker_task
    except asyncio.CancelledError:
        logger.info("Worker task cancelled")
    
    await close_db()
    await close_redis()
    logger.info("Service shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="HealthChain Document Verification Service",
    description="Medical document fraud detection and verification for insurance claims",
    version=settings.SERVICE_VERSION,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "version": settings.SERVICE_VERSION,
        "environment": settings.ENVIRONMENT
    }


# API routes
app.include_router(upload.router, prefix="/api/documents", tags=["Upload"])
app.include_router(verification.router, prefix="/api/v1/verification", tags=["Verification"])
app.include_router(review.router, prefix="/api/v1/review", tags=["Review"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Audit"])
app.include_router(healthdata.router, prefix="/api/v1/healthdata", tags=["HealthDataRegistry"])


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": settings.SERVICE_NAME,
        "version": settings.SERVICE_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
