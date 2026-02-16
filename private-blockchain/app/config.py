"""Application Configuration"""

import logging
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Database
    DATABASE_URL: str = "sqlite:///./healthchain.db"

    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True
    API_RELOAD: bool = True

    # Blockchain
    BLOCKCHAIN_NETWORK_ID: int = 10
    BLOCKCHAIN_CHAIN_ID: int = 10
    BLOCKCHAIN_GENESIS_TIMESTAMP: str = "2024-01-01T00:00:00Z"

    # Validator
    VALIDATOR_ADDRESS: str = "0x1234567890123456789012345678901234567890"
    VALIDATOR_PRIVATE_KEY: str = ""

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/blockchain.log"

    # CORS
    CORS_ORIGINS: List[str] = ["*"]  # Allow all origins for development

    # Service Integration
    FITNESS_API_URL: str = "http://localhost:8001"
    DOCUMENT_VERIFICATION_URL: str = "http://localhost:8002"
    SERVICE_TIMEOUT: int = 10
    RETRY_ATTEMPTS: int = 3

    # Performance Optimization
    CACHE_ENABLED: bool = True
    CACHE_TTL_SECONDS: int = 300  # 5 minutes
    ENABLE_QUERY_OPTIMIZATION: bool = True
    CONNECTION_POOL_SIZE: int = 10

    # Security
    ENABLE_API_KEY_AUTH: bool = False  # Disabled for development
    ENABLE_RATE_LIMITING: bool = False  # Disabled for development
    RATE_LIMIT_REQUESTS: int = 100  # requests per minute
    RATE_LIMIT_WINDOW: int = 60  # seconds
    REQUIRE_HTTPS: bool = False  # Set to True in production
    ENABLE_CORS: bool = True
    CORS_MAX_AGE: int = 3600

    # Security Headers
    ENABLE_SECURITY_HEADERS: bool = True
    HSTS_MAX_AGE: int = 31536000  # 1 year
    HSTS_INCLUDE_SUBDOMAINS: bool = True
    HSTS_PRELOAD: bool = True

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env


# Global settings instance
settings = Settings()


def setup_logging():
    """Setup logging configuration"""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Create logger
    logger = logging.getLogger("healthchain")
    logger.setLevel(log_level)

    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    # Create file handler
    file_handler = logging.FileHandler(settings.LOG_FILE)
    file_handler.setLevel(log_level)

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    # Add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


# Setup logging on import
logger = setup_logging()
