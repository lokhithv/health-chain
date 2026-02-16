"""FastAPI application for HealthChain Private Blockchain"""

import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, status, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.config import settings
from app.security import get_api_key_manager, get_rate_limiter
from app.cache import get_cache, get_policy_cache, get_claim_cache, get_fitness_cache
from core.blockchain import Blockchain
from core.state_manager import StateManager
from services.fitness_api_client import FitnessAPIClient
from services.document_verification_client import DocumentVerificationClient
from database.db import engine, SessionLocal, init_db
from app.api import transactions, policies, claims, fitness, blockchain as blockchain_routes, documents
from app.dependencies import set_blockchain, set_state_manager, get_blockchain

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("healthchain")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    logger.info("Starting HealthChain Private Blockchain API")
    
    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as db_init_error:
        logger.error(f"Failed to initialize database: {db_init_error}", exc_info=True)
        raise
    
    # Initialize caching
    if settings.CACHE_ENABLED:
        cache = get_cache()
        policy_cache = get_policy_cache()
        claim_cache = get_claim_cache()
        fitness_cache = get_fitness_cache()
        logger.info("Caching system initialized")
    
    # Initialize blockchain and state manager
    state_manager = StateManager(SessionLocal())
    state_manager.initialize()  # Initialize from database
    blockchain = Blockchain(
        validator_address=settings.VALIDATOR_ADDRESS,
        validator_private_key=settings.VALIDATOR_PRIVATE_KEY,
    )
    
    # Initialize user manager and access controller
    from services.user_manager import UserManager
    from core.access_control import AccessController
    from app.dependencies import set_user_manager, set_access_controller, set_fitness_api_client, set_document_verification_client
    
    user_manager = UserManager(SessionLocal())
    access_controller = AccessController()
    
    # Initialize service clients
    fitness_api_client = FitnessAPIClient(
        base_url=settings.FITNESS_API_URL,
        timeout=settings.SERVICE_TIMEOUT,
        max_retries=settings.RETRY_ATTEMPTS,
    )
    document_verification_client = DocumentVerificationClient(
        base_url=settings.DOCUMENT_VERIFICATION_URL,
        timeout=settings.SERVICE_TIMEOUT,
        max_retries=settings.RETRY_ATTEMPTS,
    )
    
    # Initialize security components
    if settings.ENABLE_API_KEY_AUTH:
        api_key_manager = get_api_key_manager()
        logger.info("API key authentication enabled")
    
    if settings.ENABLE_RATE_LIMITING:
        rate_limiter = get_rate_limiter()
        logger.info("Rate limiting enabled")
    
    # Set global instances for dependency injection
    set_blockchain(blockchain)
    set_state_manager(state_manager)
    set_user_manager(user_manager)
    set_access_controller(access_controller)
    set_fitness_api_client(fitness_api_client)
    set_document_verification_client(document_verification_client)
    
    logger.info(f"Blockchain initialized with {len(blockchain.chain)} blocks")
    logger.info("HealthChain Private Blockchain API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down HealthChain Private Blockchain API")
    
    # Log cache statistics if enabled
    if settings.CACHE_ENABLED:
        cache = get_cache()
        stats = cache.get_stats()
        logger.info(f"Cache statistics: {stats}")


# Create FastAPI app
app = FastAPI(
    title="HealthChain Private Blockchain API",
    description="REST API for HealthChain Private Blockchain",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=settings.CORS_MAX_AGE,
)


# Security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to responses"""
    response = await call_next(request)
    
    if settings.ENABLE_SECURITY_HEADERS:
        # HSTS header
        hsts_value = f"max-age={settings.HSTS_MAX_AGE}"
        if settings.HSTS_INCLUDE_SUBDOMAINS:
            hsts_value += "; includeSubDomains"
        if settings.HSTS_PRELOAD:
            hsts_value += "; preload"
        response.headers["Strict-Transport-Security"] = hsts_value
        
        # Other security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    return response


# Rate limiting middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Apply rate limiting to requests"""
    if settings.ENABLE_RATE_LIMITING:
        rate_limiter = get_rate_limiter()
        
        # Get client identifier (IP address)
        client_id = request.client.host if request.client else "unknown"
        
        # Get endpoint name
        endpoint = request.url.path.split("/")[3] if len(request.url.path.split("/")) > 3 else "default"
        
        # Check rate limit
        if not rate_limiter.is_allowed(client_id, endpoint):
            reset_time = rate_limiter.get_reset_time(client_id, endpoint)
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "RATE_LIMIT_EXCEEDED",
                    "message": "Too many requests",
                    "reset_time": reset_time.isoformat() if reset_time else None,
                },
            )
        
        # Add rate limit headers
        remaining = rate_limiter.get_remaining(client_id, endpoint)
        response = await call_next(request)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Limit"] = str(
            rate_limiter.limits.get(endpoint, rate_limiter.limits["default"])["requests"]
        )
        return response
    
    return await call_next(request)


# API key authentication middleware
@app.middleware("http")
async def api_key_auth_middleware(request: Request, call_next):
    """Validate API key for protected endpoints"""
    if settings.ENABLE_API_KEY_AUTH:
        # Skip auth for health and root endpoints
        if request.url.path in ["/health", "/"]:
            return await call_next(request)
        
        # Get API key from header
        api_key = request.headers.get("X-API-Key")
        
        if not api_key:
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "MISSING_API_KEY",
                    "message": "API key is required",
                },
            )
        
        # Validate API key
        api_key_manager = get_api_key_manager()
        if not api_key_manager.validate_api_key(api_key):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "error": "INVALID_API_KEY",
                    "message": "Invalid or revoked API key",
                },
            )
    
    return await call_next(request)


# Request/Response logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests and responses"""
    logger.debug(f"{request.method} {request.url.path}")
    response = await call_next(request)
    logger.debug(f"{request.method} {request.url.path} - {response.status_code}")
    return response


# Error handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle ValueError exceptions"""
    logger.error(f"ValueError: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "INVALID_VALUE",
            "message": str(exc),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
        },
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check(blockchain: Blockchain = Depends(get_blockchain)) -> Dict[str, Any]:
    """
    Health check endpoint
    
    Returns:
        Health status information
    """
    return {
        "status": "healthy",
        "service": "HealthChain Private Blockchain API",
        "version": "1.0.0",
        "blockchain_blocks": len(blockchain.chain) if blockchain else 0,
    }


# Include routers
app.include_router(
    transactions.router,
    prefix="/api/v1/transactions",
    tags=["Transactions"],
)

app.include_router(
    policies.router,
    prefix="/api/v1/policies",
    tags=["Policies"],
)

app.include_router(
    claims.router,
    prefix="/api/v1/claims",
    tags=["Claims"],
)

app.include_router(
    fitness.router,
    prefix="/api/v1/fitness",
    tags=["Fitness"],
)

app.include_router(
    blockchain_routes.router,
    prefix="/api/v1/blockchain",
    tags=["Blockchain"],
)

app.include_router(
    documents.router,
    prefix="/api/documents",
    tags=["Documents"],
)


# Root endpoint
@app.get("/", tags=["Root"])
async def root() -> Dict[str, str]:
    """
    Root endpoint
    
    Returns:
        Welcome message
    """
    return {
        "message": "Welcome to HealthChain Private Blockchain API",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
