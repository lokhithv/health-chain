# HealthChain Private Blockchain - Troubleshooting Guide

## Table of Contents

1. [Quick Diagnostics](#quick-diagnostics)
2. [API Issues](#api-issues)
3. [Database Issues](#database-issues)
4. [Blockchain Issues](#blockchain-issues)
5. [Performance Issues](#performance-issues)
6. [Security Issues](#security-issues)
7. [Integration Issues](#integration-issues)
8. [Log Analysis](#log-analysis)
9. [Health Check Interpretation](#health-check-interpretation)
10. [Getting Help](#getting-help)

## Quick Diagnostics

### Health Check

```bash
# Run comprehensive health check
bash scripts/health-check.sh

# Or using make
make health-check

# Quick API health check
curl http://localhost:8000/health
```

### Container Status

```bash
# Check if containers are running
docker-compose ps

# View container logs
docker-compose logs -f

# View specific container logs
docker-compose logs -f blockchain-api
docker-compose logs -f postgres
```

### System Resources

```bash
# Check disk space
df -h

# Check memory usage
free -h

# Check CPU usage
top

# Docker resource usage
docker stats
```

## API Issues

### API Not Responding

**Symptoms**:
- `Connection refused` error
- `curl: (7) Failed to connect`
- API endpoint returns no response

**Diagnosis**:

```bash
# Check if container is running
docker-compose ps blockchain-api

# Check if port is listening
netstat -tlnp | grep 8000

# Check API logs
docker-compose logs blockchain-api

# Test connectivity
curl -v http://localhost:8000/health
```

**Solutions**:

1. **Container not running**:
```bash
# Start container
docker-compose up -d blockchain-api

# Check startup logs
docker-compose logs blockchain-api
```

2. **Port already in use**:
```bash
# Find process using port
lsof -i :8000

# Kill process or change port in .env
API_PORT=8001
docker-compose restart blockchain-api
```

3. **API crashed**:
```bash
# View error logs
docker-compose logs blockchain-api | tail -50

# Restart API
docker-compose restart blockchain-api

# Check for memory issues
docker stats blockchain-api
```

### 500 Internal Server Error

**Symptoms**:
- API returns `500 Internal Server Error`
- Error message: "An unexpected error occurred"

**Diagnosis**:

```bash
# Check API logs for error details
docker-compose logs blockchain-api | grep -i error

# Enable debug mode
DEBUG=true
docker-compose restart blockchain-api

# Check database connection
docker-compose exec blockchain-api python -c "from database.db import engine; engine.connect()"
```

**Solutions**:

1. **Database connection error**:
```bash
# Verify database is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Verify DATABASE_URL in .env
cat .env | grep DATABASE_URL

# Test connection
docker-compose exec postgres pg_isready -U healthchain
```

2. **Missing environment variables**:
```bash
# Check required variables
docker-compose exec blockchain-api python -c "from app.config import settings; print(settings)"

# Update .env with missing variables
nano .env

# Restart API
docker-compose restart blockchain-api
```

3. **Application error**:
```bash
# Enable debug logging
LOG_LEVEL=DEBUG
docker-compose restart blockchain-api

# Check detailed error logs
docker-compose logs blockchain-api | grep -A 10 "Traceback"
```

### 401 Unauthorized

**Symptoms**:
- API returns `401 Unauthorized`
- Error message: "Invalid API key"

**Diagnosis**:

```bash
# Check if API key authentication is enabled
docker-compose exec blockchain-api python -c "from app.config import settings; print(f'API Key Enabled: {settings.API_KEY_ENABLED}')"

# Check API key header
curl -H "X-API-Key: your-key" http://localhost:8000/health
```

**Solutions**:

1. **Missing API key header**:
```bash
# Add X-API-Key header
curl -H "X-API-Key: your-api-key" http://localhost:8000/health
```

2. **Invalid API key**:
```bash
# Check valid API keys in .env
cat .env | grep API_KEY

# Update API key
API_KEYS=key1,key2,key3
docker-compose restart blockchain-api
```

3. **API key authentication disabled**:
```bash
# Enable API key authentication
API_KEY_ENABLED=true
docker-compose restart blockchain-api
```

### 429 Too Many Requests

**Symptoms**:
- API returns `429 Too Many Requests`
- Error message: "Rate limit exceeded"

**Diagnosis**:

```bash
# Check rate limiting configuration
docker-compose exec blockchain-api python -c "from app.config import settings; print(f'Rate Limit: {settings.RATE_LIMIT_ENABLED}')"

# Check request rate
docker-compose logs blockchain-api | grep "rate_limit"
```

**Solutions**:

1. **Increase rate limit**:
```bash
# Update rate limit settings
RATE_LIMIT_REQUESTS=1000
RATE_LIMIT_PERIOD=60
docker-compose restart blockchain-api
```

2. **Disable rate limiting (development only)**:
```bash
# Disable rate limiting
RATE_LIMIT_ENABLED=false
docker-compose restart blockchain-api
```

3. **Wait for rate limit window**:
```bash
# Rate limit resets after RATE_LIMIT_PERIOD seconds
# Default: 60 seconds
sleep 60
```

### CORS Errors

**Symptoms**:
- Browser console: `Access to XMLHttpRequest blocked by CORS policy`
- API returns `403 Forbidden`

**Diagnosis**:

```bash
# Check CORS configuration
docker-compose exec blockchain-api python -c "from app.config import settings; print(f'CORS Origins: {settings.CORS_ORIGINS}')"

# Test CORS headers
curl -H "Origin: http://localhost:3000" -v http://localhost:8000/health
```

**Solutions**:

1. **Add frontend URL to CORS_ORIGINS**:
```bash
# Update .env
CORS_ORIGINS=http://localhost:3000,http://localhost:8080,https://healthchain.example.com
docker-compose restart blockchain-api
```

2. **Enable CORS credentials**:
```bash
# Update .env
CORS_ALLOW_CREDENTIALS=true
docker-compose restart blockchain-api
```

## Database Issues

### Database Connection Error

**Symptoms**:
- `psycopg2.OperationalError: could not connect to server`
- `FATAL: password authentication failed`
- `FATAL: database does not exist`

**Diagnosis**:

```bash
# Check if database is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Test database connection
docker-compose exec postgres pg_isready -U healthchain

# Check DATABASE_URL
cat .env | grep DATABASE_URL
```

**Solutions**:

1. **Database not running**:
```bash
# Start database
docker-compose up -d postgres

# Wait for database to be ready
docker-compose exec postgres pg_isready -U healthchain
```

2. **Wrong credentials**:
```bash
# Check database credentials in .env
cat .env | grep -E "DB_USER|DB_PASSWORD"

# Update credentials
DB_USER=healthchain
DB_PASSWORD=secure_password
docker-compose restart postgres
```

3. **Database doesn't exist**:
```bash
# Create database
docker-compose exec postgres createdb -U healthchain healthchain_blockchain

# Or run migrations
docker-compose exec blockchain-api python -m alembic upgrade head
```

4. **Connection timeout**:
```bash
# Increase connection timeout
DATABASE_CONNECTION_TIMEOUT=60
docker-compose restart blockchain-api

# Check network connectivity
docker-compose exec blockchain-api ping postgres
```

### Database Locked

**Symptoms**:
- `database is locked` error
- Transactions fail with lock timeout
- Slow query performance

**Diagnosis**:

```bash
# Check active connections
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT * FROM pg_stat_activity;"

# Check locks
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT * FROM pg_locks;"

# Check long-running queries
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT * FROM pg_stat_statements WHERE mean_time > 1000;"
```

**Solutions**:

1. **Kill long-running query**:
```bash
# Find query PID
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT pid, query FROM pg_stat_activity WHERE state = 'active';"

# Kill query
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT pg_terminate_backend(PID);"
```

2. **Increase connection pool**:
```bash
# Update .env
DATABASE_URL=postgresql://user:password@host:5432/dbname?pool_size=30&max_overflow=50
docker-compose restart blockchain-api
```

3. **Restart database**:
```bash
# Restart database
docker-compose restart postgres

# Wait for recovery
sleep 10

# Check status
docker-compose exec postgres pg_isready -U healthchain
```

### Out of Disk Space

**Symptoms**:
- `No space left on device` error
- Database writes fail
- Backups fail

**Diagnosis**:

```bash
# Check disk usage
df -h

# Check Docker disk usage
docker system df

# Check database size
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT pg_size_pretty(pg_database_size('healthchain_blockchain'));"

# Check log file sizes
du -sh /var/lib/docker/containers/*/
```

**Solutions**:

1. **Clean up Docker**:
```bash
# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove unused networks
docker network prune

# Full cleanup
docker system prune -a
```

2. **Archive old logs**:
```bash
# Compress old logs
gzip logs/*.log

# Move to archive
mv logs/*.log.gz archive/

# Clean up old backups
bash scripts/backup-restore.sh cleanup 30
```

3. **Expand disk**:
```bash
# Check available space
df -h

# Expand volume (cloud provider specific)
# AWS: aws ec2 modify-volume
# Azure: az disk update
# GCP: gcloud compute disks resize
```

## Blockchain Issues

### Invalid Block

**Symptoms**:
- `Invalid block signature` error
- `Merkle root mismatch` error
- Block validation fails

**Diagnosis**:

```bash
# Check blockchain logs
docker-compose logs blockchain-api | grep -i "invalid\|error"

# Check block details
curl http://localhost:8000/api/v1/blockchain/blocks

# Verify block signature
docker-compose exec blockchain-api python -c "from core.blockchain import Blockchain; b = Blockchain(); print(b.validate_chain())"
```

**Solutions**:

1. **Validator key mismatch**:
```bash
# Verify validator configuration
docker-compose exec blockchain-api python -c "from app.config import settings; print(f'Validator: {settings.VALIDATOR_ADDRESS}')"

# Update validator key if needed
VALIDATOR_PRIVATE_KEY=correct_private_key
docker-compose restart blockchain-api
```

2. **Corrupted block**:
```bash
# Restore from backup
bash scripts/backup-restore.sh restore backups/db_backup_latest.sql.gz

# Restart blockchain
docker-compose restart blockchain-api
```

### Transaction Rejected

**Symptoms**:
- `Invalid transaction signature` error
- `Invalid nonce` error
- Transaction not added to block

**Diagnosis**:

```bash
# Check transaction logs
docker-compose logs blockchain-api | grep -i "transaction"

# Check pending transactions
curl http://localhost:8000/api/v1/transactions

# Verify transaction signature
docker-compose exec blockchain-api python -c "from core.transaction import Transaction; t = Transaction(...); print(t.verify_signature())"
```

**Solutions**:

1. **Invalid signature**:
```bash
# Ensure transaction is signed with correct private key
# Check sender's private key
# Verify transaction data hasn't been modified
```

2. **Invalid nonce**:
```bash
# Check sender's current nonce
curl http://localhost:8000/api/v1/transactions?sender=0x...

# Use correct nonce (current + 1)
# Resubmit transaction with correct nonce
```

3. **Insufficient permissions**:
```bash
# Check sender's role
curl http://localhost:8000/api/v1/users/0x.../role

# Verify role has permission for action
# Contact administrator to grant permission
```

## Performance Issues

### Slow API Response

**Symptoms**:
- API response time > 1 second
- Requests timeout
- High latency

**Diagnosis**:

```bash
# Check response times
docker-compose logs blockchain-api | grep "response_time"

# Profile application
docker-compose exec blockchain-api python -m cProfile -s cumulative app/main.py

# Check database query performance
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT * FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# Check system resources
docker stats blockchain-api
```

**Solutions**:

1. **Optimize database queries**:
```bash
# Add indexes
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "CREATE INDEX idx_policies_holder ON policies(holder_id);"

# Analyze query plans
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "EXPLAIN ANALYZE SELECT * FROM policies WHERE holder_id = '0x...';"
```

2. **Enable caching**:
```bash
# Update .env
QUERY_CACHE_ENABLED=true
RESPONSE_CACHE_ENABLED=true
docker-compose restart blockchain-api
```

3. **Increase resources**:
```bash
# Update docker-compose.yml
services:
  blockchain-api:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G

docker-compose restart blockchain-api
```

### High Memory Usage

**Symptoms**:
- Memory usage > 80%
- Out of memory errors
- Container killed by system

**Diagnosis**:

```bash
# Check memory usage
docker stats blockchain-api

# Check for memory leaks
docker-compose logs blockchain-api | grep -i "memory"

# Profile memory usage
docker-compose exec blockchain-api python -m memory_profiler app/main.py
```

**Solutions**:

1. **Reduce cache size**:
```bash
# Update .env
QUERY_CACHE_SIZE=50
STATE_CACHE_SIZE=50
docker-compose restart blockchain-api
```

2. **Reduce connection pool**:
```bash
# Update .env
DATABASE_URL=postgresql://user:password@host:5432/dbname?pool_size=10&max_overflow=20
docker-compose restart blockchain-api
```

3. **Increase container memory**:
```bash
# Update docker-compose.yml
services:
  blockchain-api:
    deploy:
      resources:
        limits:
          memory: 4G

docker-compose restart blockchain-api
```

### High CPU Usage

**Symptoms**:
- CPU usage > 80%
- Slow response times
- System becomes unresponsive

**Diagnosis**:

```bash
# Check CPU usage
docker stats blockchain-api

# Check running processes
docker top blockchain-api

# Profile CPU usage
docker-compose exec blockchain-api python -m cProfile -s cumulative app/main.py
```

**Solutions**:

1. **Optimize cryptographic operations**:
```bash
# Use hardware acceleration if available
# Update .env
CRYPTO_HARDWARE_ACCELERATION=true
docker-compose restart blockchain-api
```

2. **Reduce block creation frequency**:
```bash
# Update .env
BLOCKCHAIN_BLOCK_TIME=30
docker-compose restart blockchain-api
```

3. **Increase CPU allocation**:
```bash
# Update docker-compose.yml
services:
  blockchain-api:
    deploy:
      resources:
        limits:
          cpus: '4'

docker-compose restart blockchain-api
```

## Security Issues

### SSL Certificate Error

**Symptoms**:
- `SSL: CERTIFICATE_VERIFY_FAILED` error
- `SSL: WRONG_VERSION_NUMBER` error
- HTTPS connection fails

**Diagnosis**:

```bash
# Check certificate validity
openssl x509 -in certs/cert.pem -text -noout

# Check certificate expiration
openssl x509 -in certs/cert.pem -noout -dates

# Test SSL connection
openssl s_client -connect localhost:443
```

**Solutions**:

1. **Renew expired certificate**:
```bash
# Using Let's Encrypt
sudo certbot renew

# Copy new certificate
sudo cp /etc/letsencrypt/live/healthchain.example.com/fullchain.pem certs/cert.pem
sudo cp /etc/letsencrypt/live/healthchain.example.com/privkey.pem certs/key.pem
sudo chown $USER:$USER certs/*

# Restart API
docker-compose restart blockchain-api
```

2. **Fix certificate path**:
```bash
# Verify certificate path in .env
cat .env | grep SSL_CERT_PATH

# Update path if needed
SSL_CERT_PATH=/etc/healthchain/certs/cert.pem
docker-compose restart blockchain-api
```

### Unauthorized Access

**Symptoms**:
- Unauthorized API calls succeed
- Users can access data they shouldn't
- Access control not enforced

**Diagnosis**:

```bash
# Check access control logs
docker-compose logs blockchain-api | grep -i "access\|unauthorized"

# Verify user roles
curl http://localhost:8000/api/v1/users/0x.../role

# Check access control configuration
docker-compose exec blockchain-api python -c "from core.access_control import AccessController; ac = AccessController(); print(ac.get_permissions())"
```

**Solutions**:

1. **Enable API key authentication**:
```bash
# Update .env
API_KEY_ENABLED=true
API_KEYS=key1,key2,key3
docker-compose restart blockchain-api
```

2. **Fix user roles**:
```bash
# Update user role
curl -X PUT http://localhost:8000/api/v1/users/0x.../role -d '{"role": "HOLDER"}'

# Verify role update
curl http://localhost:8000/api/v1/users/0x.../role
```

3. **Enable access control logging**:
```bash
# Update .env
AUDIT_LOG_ACCESS_CONTROL=true
LOG_LEVEL=DEBUG
docker-compose restart blockchain-api
```

## Integration Issues

### Fitness API Connection Error

**Symptoms**:
- `Connection refused` to fitness API
- Fitness data import fails
- Timeout errors

**Diagnosis**:

```bash
# Check fitness API URL
cat .env | grep FITNESS_API_URL

# Test connectivity
curl http://localhost:8001/health

# Check logs
docker-compose logs blockchain-api | grep -i "fitness"
```

**Solutions**:

1. **Fitness API not running**:
```bash
# Start fitness API service
docker-compose up -d fitness-api

# Wait for startup
sleep 5

# Test connectivity
curl http://localhost:8001/health
```

2. **Wrong URL**:
```bash
# Update .env
FITNESS_API_URL=http://fitness-api:8001
docker-compose restart blockchain-api
```

3. **Network connectivity**:
```bash
# Check network
docker network ls

# Verify services on same network
docker inspect healthchain_default | grep -A 20 "Containers"
```

### Document Verification Service Error

**Symptoms**:
- Document verification fails
- `Connection refused` error
- Verification timeout

**Diagnosis**:

```bash
# Check document verification URL
cat .env | grep DOCUMENT_VERIFICATION_URL

# Test connectivity
curl http://localhost:8002/health

# Check logs
docker-compose logs blockchain-api | grep -i "document"
```

**Solutions**:

1. **Service not running**:
```bash
# Start document verification service
docker-compose up -d document-verification

# Wait for startup
sleep 5

# Test connectivity
curl http://localhost:8002/health
```

2. **Wrong URL**:
```bash
# Update .env
DOCUMENT_VERIFICATION_URL=http://document-verification:8002
docker-compose restart blockchain-api
```

## Log Analysis

### Viewing Logs

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f blockchain-api

# View last 100 lines
docker-compose logs --tail=100

# View logs with timestamps
docker-compose logs -f --timestamps

# Save logs to file
docker-compose logs > logs_backup.txt
```

### Filtering Logs

```bash
# Filter by level
docker-compose logs blockchain-api | grep -i "error"
docker-compose logs blockchain-api | grep -i "warning"

# Filter by component
docker-compose logs blockchain-api | grep "blockchain"
docker-compose logs blockchain-api | grep "transaction"

# Filter by time
docker-compose logs --since 10m
docker-compose logs --until 5m
```

### Log Levels

| Level | Meaning | Example |
|-------|---------|---------|
| DEBUG | Detailed diagnostic information | Variable values, function calls |
| INFO | General informational messages | Service startup, transaction confirmed |
| WARNING | Warning messages for potential issues | Deprecated API, high memory usage |
| ERROR | Error messages for failures | Database connection failed |
| CRITICAL | Critical errors requiring immediate attention | Out of disk space, security breach |

## Health Check Interpretation

### Health Check Response

```json
{
  "status": "healthy",
  "service": "HealthChain Private Blockchain API",
  "version": "1.0.0",
  "blockchain_blocks": 42
}
```

### Status Meanings

| Status | Meaning | Action |
|--------|---------|--------|
| healthy | All systems operational | None required |
| degraded | Some systems not optimal | Monitor and investigate |
| unhealthy | Critical systems down | Immediate action required |

### Health Check Details

```bash
# Run detailed health check
bash scripts/health-check.sh

# Output includes:
# - Docker daemon status
# - Container status
# - API responsiveness
# - Database connectivity
# - Disk space usage
# - Memory usage
# - CPU usage
# - Recent errors
```

## Getting Help

### Collect Diagnostic Information

```bash
# Create diagnostic bundle
mkdir -p diagnostics
docker-compose ps > diagnostics/containers.txt
docker-compose logs > diagnostics/logs.txt
docker stats --no-stream > diagnostics/stats.txt
df -h > diagnostics/disk.txt
free -h > diagnostics/memory.txt
env | grep -E "DATABASE|API|VALIDATOR" > diagnostics/config.txt
```

### Contact Support

When reporting issues, include:
1. Diagnostic bundle (see above)
2. Steps to reproduce
3. Expected vs actual behavior
4. Environment (OS, Docker version, etc.)
5. Recent changes or updates

### Documentation References

- [Configuration Guide](CONFIGURATION_GUIDE.md) - Configuration options
- [Deployment Guide](DEPLOYMENT_GUIDE.md) - Deployment procedures
- [Architecture Documentation](ARCHITECTURE.md) - System design
- [Quick Start Guide](QUICK_START.md) - Quick setup instructions

### Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
