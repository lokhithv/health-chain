"""
Configuration management for document verification service
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import Literal
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Server
    SERVICE_NAME: str = "document-verification-service"
    SERVICE_VERSION: str = "1.0.0"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = True
    
    # Security
    SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Storage
    STORAGE_TYPE: Literal["local", "s3", "ipfs"] = "local"
    STORAGE_PATH: str = "./storage"
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: str = "pdf,jpg,jpeg,png"
    
    @property
    def allowed_extensions_list(self) -> list[str]:
        """Convert comma-separated extensions to list"""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(',')]
    
    # AWS S3
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "healthchain-documents"
    S3_ENCRYPTION: str = "AES256"
    
    # IPFS
    IPFS_HOST: str = "127.0.0.1"
    IPFS_PORT: int = 5001
    IPFS_GATEWAY: str = "https://ipfs.io/ipfs/"
    
    # Database
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "healthchain_verification"
    REDIS_URI: str = "redis://localhost:6379/0"
    
    # OCR
    OCR_ENGINE: Literal["paddleocr", "tesseract", "easyocr"] = "paddleocr"
    OCR_LANGUAGE: str = "en"
    OCR_CONFIDENCE_THRESHOLD: float = 0.7
    
    # Verification Thresholds
    AUTO_APPROVE_THRESHOLD: float = 0.9
    MANUAL_REVIEW_THRESHOLD: float = 0.6
    AUTO_REJECT_THRESHOLD: float = 0.3
    
    # Features
    ENABLE_TAMPER_DETECTION: bool = True
    ENABLE_DUPLICATE_DETECTION: bool = True
    ENABLE_PROVIDER_VALIDATION: bool = True
    
    # Blockchain
    BLOCKCHAIN_RPC_URL: str = "http://localhost:8545"
    VERIFICATION_CONTRACT_ADDRESS: str = ""
    HEALTHDATAREGISTRY_CONTRACT_ADDRESS: str = ""
    ORACLE_PRIVATE_KEY: str = ""
    CHAINLINK_NODE_URL: str = "http://localhost:6688"

    ENABLE_BLOCKCHAIN_ANCHORING: bool = True
    
    # Compliance
    RETENTION_DAYS: int = 730
    ENABLE_AUDIT_LOG: bool = True
    MERKLE_BATCH_SIZE: int = 100
    MERKLE_ANCHOR_INTERVAL_HOURS: int = 24
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 10
    RATE_LIMIT_PER_HOUR: int = 100
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    LOG_LEVEL: str = "INFO"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )


# Global settings instance
settings = Settings()


# Create storage directories
def setup_directories():
    """Create necessary directories"""
    os.makedirs(settings.STORAGE_PATH, exist_ok=True)
    os.makedirs(f"{settings.STORAGE_PATH}/originals", exist_ok=True)
    os.makedirs(f"{settings.STORAGE_PATH}/processed", exist_ok=True)
    os.makedirs(f"{settings.STORAGE_PATH}/reports", exist_ok=True)
    os.makedirs("./logs", exist_ok=True)
