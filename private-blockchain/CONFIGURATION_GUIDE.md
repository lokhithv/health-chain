# HealthChain Private Blockchain - Configuration Guide

## Table of Contents

1. [Overview](#overview)
2. [Environment Variables](#environment-variables)
3. [Database Configuration](#database-configuration)
4. [API Configuration](#api-configuration)
5. [Validator Configuration](#validator-configuration)
6. [Security Settings](#security-settings)
7. [External Service Integration](#external-service-integration)
8. [Logging Configuration](#logging-configuration)
9. [Performance Tuning](#performance-tuning)
10. [Monitoring Configuration](#monitoring-configuration)

## Overview

The HealthChain Private Blockchain is configured through environment variables defined in `.env` files. This guide covers all available configuration options and their purposes.

### Configuration Files

- **Development**: `.env` - Used for local development
- **Production**: `.env.production` - Used for production deployments
- **Example**: `.env.example` - Template with default values

### Configuration Hierarchy

1. Environment variables (highest priority)
2. `.env` file in project root
3. Default values in `app/config.py` (lowest priority)

## Environment Variables

### Core Settings

#### ENVIRONMENT
- **Type**: String
- **Values**: `development`, `production`, `staging`
- **Default**: `development`
- **Description**: Deployment environment
- **Example**: `ENVIRONMENT=production`

#### DEBUG
- **Type**: Boolean
- **Values**: `true`, `false`
- **Default**: `true` (development), `false` (production)
- **Description**: Enable debug mode (verbose logging, auto-reload)
- **Example**: `DEBUG=false`

#### LOG_LEVEL
- **Type**: String
- **Values**: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
- **Default**: `INFO`
- **Description**: Logging verbosity level
- **Example**: `LOG_LEVEL=DEBUG`

#### LOG_FILE
- **Type**: String
- **Default**: `logs/blockchain.log`
- **Description**: Path to log file
- **Example**: `LOG_FILE=/var/log/healthchain/blockchain.log`

## Database Configuration

### SQLite (Development)

```bash
# SQLite database file
DATABASE_URL=sqlite:///./healthchain.db

# Or with absolute path
DATABASE_URL=sqlite:////var/lib/healthchain/blockchain.db
```

**Advantages**:
- No external dependencies
- Easy setup for development
- Single file storage

**Limitations**:
- Not suitable for production
- Limited concurrent access
- No built-in replication

### PostgreSQL (Production)

```bash
# PostgreSQL connection string
DATABASE_URL=postgresql://user:password@host:5432/dbname

# With SSL
DATABASE_URL=postgresql://user:password@host:5432/dbname?sslmode=require

# With connection pooling
DATABASE_URL=postgresql://user:password@host:5432/dbname?pool_size=20&max_overflow=40
```

**Connection Parameters**:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `user` | Database user | `healthchain` |
| `password` | Database password | Required |
| `host` | Database host | `localhost` |
| `port` | Database port | `5432` |
| `dbname` | Database name | `healthchain_blockchain` |
| `sslmode` | SSL mode (disable, allow, prefer, require) | `prefer` |
| `pool_size` | Connection pool size | `10` |
| `max_overflow` | Max overflow connections | `20` |

**Example Production Configuration**:

```bash
DATABASE_URL=postgresql://healthchain_prod:secure_password@db.example.com:5432/healthchain_blockchain_prod?sslmode=require&pool_size=20
```

### Database Optimization

#### Connection Pooling

```bash
# Increase pool size for high concurrency
DATABASE_URL=postgresql://user:password@host:5432/dbname?pool_size=30&max_overflow=50

# Recommended values:
# - Development: pool_size=5, max_overflow=10
# - Production: pool_size=20, max_overflow=40
# - High-traffic: pool_size=50, max_overflow=100
```

#### Connection Timeout

```bash
# Connection timeout in seconds
DATABASE_CONNECTION_TIMEOUT=30

# Statement timeout in seconds
DATABASE_STATEMENT_TIMEOUT=300
```

## API Configuration

### Host and Port

```bash
# API host (0.0.0.0 for all interfaces)
API_HOST=0.0.0.0

# API port
API_PORT=8000

# API domain (for CORS and external URLs)
API_DOMAIN=healthchain.example.com
```

### CORS Configuration

```bash
# Allowed origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8080,https://healthchain.example.com

# Allow credentials
CORS_ALLOW_CREDENTIALS=true

# Allowed methods
CORS_ALLOW_METHODS=GET,POST,PUT,DELETE,OPTIONS

# Allowed headers
CORS_ALLOW_HEADERS=Content-Type,Authorization,X-API-Key
```

### API Reload

```bash
# Auto-reload on code changes (development only)
API_RELOAD=true

# Number of worker processes (production)
API_WORKERS=4
```

## Validator Configuration

### Validator Address

```bash
# Validator address (40-character hex string)
VALIDATOR_ADDRESS=0x1234567890123456789012345678901234567890
```

### Validator Private Key

```bash
# Validator private key (64-character hex string, no 0x prefix)
VALIDATOR_PRIVATE_KEY=abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890

# Or load from file
VALIDATOR_PRIVATE_KEY_FILE=/etc/healthchain/validator.key
```

**Security Note**: Never commit private keys to version control. Use environment variables or secure key management systems.

### Blockchain Settings

```bash
# Network ID
BLOCKCHAIN_NETWORK_ID=10

# Chain ID
BLOCKCHAIN_CHAIN_ID=10

# Genesis timestamp
BLOCKCHAIN_GENESIS_TIMESTAMP=2024-01-01T00:00:00Z

# Block time (seconds)
BLOCKCHAIN_BLOCK_TIME=15

# Max transactions per block
BLOCKCHAIN_MAX_TRANSACTIONS_PER_BLOCK=100
```

## Security Settings

### API Key Authentication

```bash
# Enable API key authentication
API_KEY_ENABLED=true

# API key header name
API_KEY_HEADER=X-API-Key

# Valid API keys (comma-separated)
API_KEYS=key1,key2,key3

# Or load from file
API_KEYS_FILE=/etc/healthchain/api_keys.txt
```

### Rate Limiting

```bash
# Enable rate limiting
RATE_LIMIT_ENABLED=true

# Requests per period
RATE_LIMIT_REQUESTS=100

# Time period in seconds
RATE_LIMIT_PERIOD=60

# Rate limit by IP address
RATE_LIMIT_BY_IP=true

# Rate limit by API key
RATE_LIMIT_BY_KEY=true
```

### HTTPS/SSL

```bash
# Enable HTTPS
HTTPS_ENABLED=true

# SSL certificate path
SSL_CERT_PATH=/etc/healthchain/certs/cert.pem

# SSL key path
SSL_KEY_PATH=/etc/healthchain/certs/key.pem

# SSL key password (if encrypted)
SSL_KEY_PASSWORD=

# Minimum TLS version
SSL_MIN_VERSION=TLSv1.2
```

### Secret Key

```bash
# Secret key for signing (minimum 32 characters)
SECRET_KEY=your-secret-key-minimum-32-characters-long

# Token expiration (seconds)
TOKEN_EXPIRATION=3600

# Refresh token expiration (seconds)
REFRESH_TOKEN_EXPIRATION=604800
```

## External Service Integration

### Fitness API Service

```bash
# Fitness API base URL
FITNESS_API_URL=http://localhost:8001

# Fitness API key
FITNESS_API_KEY=your-fitness-api-key

# Fitness API timeout (seconds)
FITNESS_API_TIMEOUT=10

# Fitness API retry attempts
FITNESS_API_RETRY_ATTEMPTS=3

# Fitness API retry delay (seconds)
FITNESS_API_RETRY_DELAY=1
```

### Document Verification Service

```bash
# Document verification base URL
DOCUMENT_VERIFICATION_URL=http://localhost:8002

# Document verification API key
DOCUMENT_VERIFICATION_KEY=your-document-verification-key

# Document verification timeout (seconds)
DOCUMENT_VERIFICATION_TIMEOUT=10

# Document verification retry attempts
DOCUMENT_VERIFICATION_RETRY_ATTEMPTS=3

# Document verification retry delay (seconds)
DOCUMENT_VERIFICATION_RETRY_DELAY=1
```

### Service Integration Settings

```bash
# Global service timeout (seconds)
SERVICE_TIMEOUT=10

# Global retry attempts
RETRY_ATTEMPTS=3

# Global retry delay (seconds)
RETRY_DELAY=1

# Circuit breaker enabled
CIRCUIT_BREAKER_ENABLED=true

# Circuit breaker threshold
CIRCUIT_BREAKER_THRESHOLD=5

# Circuit breaker timeout (seconds)
CIRCUIT_BREAKER_TIMEOUT=60
```

## Logging Configuration

### Log Levels

```bash
# Application log level
LOG_LEVEL=INFO

# Database log level
DATABASE_LOG_LEVEL=WARNING

# API log level
API_LOG_LEVEL=INFO

# Blockchain log level
BLOCKCHAIN_LOG_LEVEL=DEBUG
```

### Log Output

```bash
# Log file path
LOG_FILE=logs/blockchain.log

# Log file max size (MB)
LOG_FILE_MAX_SIZE=100

# Log file backup count
LOG_FILE_BACKUP_COUNT=10

# Log to console
LOG_TO_CONSOLE=true

# Log to file
LOG_TO_FILE=true

# Log format
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

### Audit Logging

```bash
# Enable audit logging
AUDIT_LOGGING_ENABLED=true

# Audit log file
AUDIT_LOG_FILE=logs/audit.log

# Audit log retention (days)
AUDIT_LOG_RETENTION=365

# Log policy changes
AUDIT_LOG_POLICIES=true

# Log claim changes
AUDIT_LOG_CLAIMS=true

# Log fitness data changes
AUDIT_LOG_FITNESS=true

# Log access control decisions
AUDIT_LOG_ACCESS_CONTROL=true
```

## Performance Tuning

### Database Performance

```bash
# Enable query caching
QUERY_CACHE_ENABLED=true

# Query cache size (MB)
QUERY_CACHE_SIZE=100

# Query cache TTL (seconds)
QUERY_CACHE_TTL=300

# Enable connection pooling
CONNECTION_POOLING_ENABLED=true

# Connection pool size
CONNECTION_POOL_SIZE=20

# Connection pool timeout (seconds)
CONNECTION_POOL_TIMEOUT=30
```

### Application Performance

```bash
# Enable response caching
RESPONSE_CACHE_ENABLED=true

# Response cache TTL (seconds)
RESPONSE_CACHE_TTL=60

# Enable compression
COMPRESSION_ENABLED=true

# Compression level (1-9)
COMPRESSION_LEVEL=6

# Max request size (MB)
MAX_REQUEST_SIZE=10

# Max response size (MB)
MAX_RESPONSE_SIZE=50
```

### Blockchain Performance

```bash
# Block creation interval (seconds)
BLOCK_CREATION_INTERVAL=15

# Transaction pool size
TRANSACTION_POOL_SIZE=1000

# Merkle tree cache enabled
MERKLE_TREE_CACHE_ENABLED=true

# State cache enabled
STATE_CACHE_ENABLED=true

# State cache size (MB)
STATE_CACHE_SIZE=100
```

## Monitoring Configuration

### Health Check

```bash
# Health check enabled
HEALTH_CHECK_ENABLED=true

# Health check interval (seconds)
HEALTH_CHECK_INTERVAL=30

# Health check timeout (seconds)
HEALTH_CHECK_TIMEOUT=5
```

### Metrics

```bash
# Enable metrics collection
METRICS_ENABLED=true

# Metrics port
METRICS_PORT=9090

# Metrics path
METRICS_PATH=/metrics

# Metrics retention (hours)
METRICS_RETENTION=24
```

### Alerting

```bash
# Enable alerting
ALERTING_ENABLED=true

# Alert email recipients
ALERT_EMAIL_RECIPIENTS=admin@example.com,ops@example.com

# Alert webhook URL
ALERT_WEBHOOK_URL=https://alerts.example.com/webhook

# Alert threshold (error rate %)
ALERT_ERROR_RATE_THRESHOLD=5

# Alert threshold (response time ms)
ALERT_RESPONSE_TIME_THRESHOLD=1000
```

## Configuration Examples

### Development Configuration

```bash
# .env (development)
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
DATABASE_URL=sqlite:///./healthchain.db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:8080
VALIDATOR_ADDRESS=0x1234567890123456789012345678901234567890
VALIDATOR_PRIVATE_KEY=abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890
FITNESS_API_URL=http://localhost:8001
DOCUMENT_VERIFICATION_URL=http://localhost:8002
```

### Production Configuration

```bash
# .env.production (production)
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
DATABASE_URL=postgresql://healthchain_prod:secure_password@db.example.com:5432/healthchain_blockchain_prod?sslmode=require&pool_size=20
API_HOST=0.0.0.0
API_PORT=8000
API_DOMAIN=healthchain.example.com
CORS_ORIGINS=https://healthchain.example.com
VALIDATOR_ADDRESS=0x1234567890123456789012345678901234567890
VALIDATOR_PRIVATE_KEY=abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890
API_KEY_ENABLED=true
RATE_LIMIT_ENABLED=true
HTTPS_ENABLED=true
SSL_CERT_PATH=/etc/healthchain/certs/cert.pem
SSL_KEY_PATH=/etc/healthchain/certs/key.pem
FITNESS_API_URL=https://fitness-api.example.com
DOCUMENT_VERIFICATION_URL=https://document-verification.example.com
METRICS_ENABLED=true
ALERTING_ENABLED=true
```

## Configuration Validation

### Checking Configuration

```bash
# View current configuration
docker-compose exec blockchain-api python -c "from app.config import settings; print(settings)"

# Validate database connection
docker-compose exec blockchain-api python -c "from database.db import engine; engine.connect()"

# Validate API key configuration
docker-compose exec blockchain-api python -c "from app.config import settings; print(f'API Key Enabled: {settings.API_KEY_ENABLED}')"
```

### Common Configuration Issues

#### Database Connection Error

**Problem**: `psycopg2.OperationalError: could not connect to server`

**Solution**:
1. Verify DATABASE_URL is correct
2. Check database host is reachable
3. Verify database credentials
4. Check firewall rules

```bash
# Test connection
docker-compose exec blockchain-api python -c "from database.db import engine; engine.connect()"
```

#### API Key Not Working

**Problem**: `401 Unauthorized`

**Solution**:
1. Verify API_KEY_ENABLED is true
2. Check API key is in API_KEYS list
3. Verify X-API-Key header is set correctly

```bash
# Test API key
curl -H "X-API-Key: your-api-key" http://localhost:8000/health
```

#### CORS Issues

**Problem**: `Access to XMLHttpRequest blocked by CORS policy`

**Solution**:
1. Verify frontend URL is in CORS_ORIGINS
2. Check CORS_ALLOW_CREDENTIALS setting
3. Verify CORS_ALLOW_METHODS includes needed methods

```bash
# Check CORS configuration
curl -H "Origin: http://localhost:3000" -v http://localhost:8000/health
```

## Best Practices

1. **Never commit secrets**: Use environment variables or secure key management
2. **Use strong passwords**: Minimum 16 characters with mixed case and numbers
3. **Enable HTTPS in production**: Always use SSL/TLS for external connections
4. **Monitor logs**: Regularly review logs for errors and security issues
5. **Backup configuration**: Keep backups of production configuration
6. **Test configuration changes**: Test in staging before production
7. **Document custom settings**: Document any custom configuration values
8. **Rotate secrets regularly**: Change API keys and passwords periodically

## Related Documentation

- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Deployment procedures
- [Troubleshooting Guide](TROUBLESHOOTING_GUIDE.md) - Common issues and solutions
- [Architecture Documentation](ARCHITECTURE.md) - System design and components
- [Quick Start Guide](QUICK_START.md) - Quick setup instructions
