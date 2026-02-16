# HealthChain Private Blockchain - Deployment Guide

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Development Deployment](#development-deployment)
3. [Production Deployment](#production-deployment)
4. [Configuration](#configuration)
5. [Database Management](#database-management)
6. [Monitoring and Health Checks](#monitoring-and-health-checks)
7. [Troubleshooting](#troubleshooting)
8. [Backup and Recovery](#backup-and-recovery)

## Prerequisites

### System Requirements

- **OS**: Linux (Ubuntu 20.04+, CentOS 8+) or macOS
- **CPU**: 2+ cores
- **RAM**: 4GB minimum (8GB recommended)
- **Disk**: 20GB minimum (50GB recommended)
- **Network**: Internet connectivity for pulling Docker images

### Software Requirements

- Docker 20.10+
- Docker Compose 2.0+
- Python 3.11+ (for local development)
- Git

### Installation

#### Ubuntu/Debian

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

#### macOS

```bash
# Install Docker Desktop from https://www.docker.com/products/docker-desktop
# Docker Compose is included with Docker Desktop
```

## Development Deployment

### Quick Start

1. **Clone the repository**

```bash
git clone <repository-url>
cd private-blockchain
```

2. **Create environment file**

```bash
cp .env.example .env
```

3. **Start services**

```bash
# Using docker-compose
docker-compose up -d

# Or using make
make up
```

4. **Run migrations**

```bash
docker-compose exec blockchain-api python -m alembic upgrade head
```

5. **Verify deployment**

```bash
# Check health
make health-check

# View logs
make logs

# Run tests
make test
```

### Accessing Services

- **API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: localhost:5432
- **Redis**: localhost:6379 (if enabled)

### Development Commands

```bash
# View logs
make logs
make logs-api
make logs-db

# Run tests
make test
make test-coverage

# Format and lint code
make format
make lint

# Database shell
make db-shell

# API shell
make api-shell

# Stop services
make down

# Clean up
make clean
```

## Production Deployment

### Pre-Deployment Checklist

- [ ] Review and update `.env.production`
- [ ] Generate SSL certificates
- [ ] Configure database backups
- [ ] Set up monitoring and alerting
- [ ] Configure firewall rules
- [ ] Plan maintenance windows
- [ ] Test backup and restore procedures

### Deployment Steps

1. **Prepare environment**

```bash
# Copy production environment file
cp .env.production.example .env.production

# Edit with production values
nano .env.production
```

2. **Generate SSL certificates**

```bash
# Using Let's Encrypt with Certbot
sudo certbot certonly --standalone -d healthchain.example.com

# Copy certificates to project
sudo cp /etc/letsencrypt/live/healthchain.example.com/fullchain.pem certs/cert.pem
sudo cp /etc/letsencrypt/live/healthchain.example.com/privkey.pem certs/key.pem
sudo chown $USER:$USER certs/*
```

3. **Deploy services**

```bash
# Using deployment script
bash scripts/deploy-prod.sh

# Or using make
make deploy-prod
```

4. **Verify deployment**

```bash
# Check health
bash scripts/health-check.sh

# View logs
docker-compose logs -f blockchain-api

# Test API
curl https://healthchain.example.com/health
```

### Production Configuration

Key environment variables for production:

```bash
# Environment
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://healthchain.example.com

# Security
SECRET_KEY=<generate-secure-key>
API_KEY_ENABLED=true
RATE_LIMIT_ENABLED=true

# External Services
FITNESS_API_URL=https://fitness-api.example.com
DOCUMENT_VERIFICATION_URL=https://document-verification.example.com
```

## Configuration

### Environment Variables

#### Database Configuration

```bash
DB_USER=healthchain_prod
DB_PASSWORD=<secure-password>
DB_NAME=healthchain_blockchain_prod
DB_HOST=postgres
DB_PORT=5432
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

#### API Configuration

```bash
API_HOST=0.0.0.0
API_PORT=8000
API_DOMAIN=healthchain.example.com
CORS_ORIGINS=https://healthchain.example.com
```

#### Validator Configuration

```bash
VALIDATOR_ADDRESS=validator_prod_1
VALIDATOR_PRIVATE_KEY=<private-key>
```

#### Security Configuration

```bash
SECRET_KEY=<min-32-chars>
API_KEY_ENABLED=true
API_KEY_HEADER=X-API-Key
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60
```

#### External Services

```bash
FITNESS_API_URL=https://fitness-api.example.com
FITNESS_API_KEY=<api-key>
DOCUMENT_VERIFICATION_URL=https://document-verification.example.com
DOCUMENT_VERIFICATION_KEY=<api-key>
```

### Docker Compose Profiles

Development (default):
```bash
docker-compose up -d
```

Production (with Redis and Nginx):
```bash
docker-compose --profile production up -d
```

## Database Management

### Migrations

```bash
# Run all pending migrations
docker-compose exec blockchain-api python -m alembic upgrade head

# Create new migration
docker-compose exec blockchain-api python -m alembic revision --autogenerate -m "Description"

# View migration history
docker-compose exec blockchain-api python -m alembic history

# Downgrade to previous version
docker-compose exec blockchain-api python -m alembic downgrade -1
```

### Backups

```bash
# Create backup
bash scripts/backup-restore.sh backup

# Create full backup
bash scripts/backup-restore.sh backup-full

# List backups
bash scripts/backup-restore.sh list

# Restore from backup
bash scripts/backup-restore.sh restore backups/db_backup_20240101_120000.sql.gz

# Verify backup
bash scripts/backup-restore.sh verify backups/db_backup_20240101_120000.sql.gz

# Clean old backups (>30 days)
bash scripts/backup-restore.sh cleanup 30
```

### Database Maintenance

```bash
# View database statistics
make db-stats

# View connection statistics
make db-connections

# View slow queries
make db-slow-queries

# Vacuum database
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "VACUUM ANALYZE;"

# Reindex database
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "REINDEX DATABASE healthchain_blockchain;"
```

## Monitoring and Health Checks

### Health Check Script

```bash
# Run comprehensive health checks
bash scripts/health-check.sh

# Or using make
make health-check
```

Checks performed:
- Docker daemon and containers
- API responsiveness
- Database connectivity
- Redis connectivity (if enabled)
- Disk space usage
- Memory usage
- CPU usage
- Recent errors in logs

### Monitoring Endpoints

```bash
# Health check
curl http://localhost:8000/health

# API documentation
curl http://localhost:8000/docs

# OpenAPI schema
curl http://localhost:8000/openapi.json
```

### Logging

```bash
# View all logs
docker-compose logs -f

# View API logs
docker-compose logs -f blockchain-api

# View database logs
docker-compose logs -f postgres

# View logs with timestamps
docker-compose logs -f --timestamps

# View last 100 lines
docker-compose logs --tail=100
```

### Performance Monitoring

```bash
# Monitor container resource usage
docker stats

# View container processes
docker top healthchain-blockchain-api

# Inspect container
docker inspect healthchain-blockchain-api
```

## Troubleshooting

### Common Issues

#### API not responding

```bash
# Check if container is running
docker-compose ps

# View API logs
docker-compose logs blockchain-api

# Restart API
docker-compose restart blockchain-api

# Check health
curl http://localhost:8000/health
```

#### Database connection errors

```bash
# Check if database is running
docker-compose ps postgres

# View database logs
docker-compose logs postgres

# Check database connectivity
docker-compose exec postgres pg_isready -U healthchain

# Restart database
docker-compose restart postgres
```

#### High memory usage

```bash
# Check memory usage
free -h

# View container memory usage
docker stats

# Restart services
docker-compose restart

# Check for memory leaks in logs
docker-compose logs blockchain-api | grep -i memory
```

#### Disk space issues

```bash
# Check disk usage
df -h

# Clean up Docker
docker system prune -a

# Remove old backups
bash scripts/backup-restore.sh cleanup 30

# Check log file sizes
du -sh /var/lib/docker/containers/*/
```

#### SSL certificate issues

```bash
# Check certificate validity
openssl x509 -in certs/cert.pem -text -noout

# Renew certificate
sudo certbot renew

# Copy new certificate
sudo cp /etc/letsencrypt/live/healthchain.example.com/fullchain.pem certs/cert.pem
sudo cp /etc/letsencrypt/live/healthchain.example.com/privkey.pem certs/key.pem
sudo chown $USER:$USER certs/*

# Restart Nginx
docker-compose restart nginx
```

### Debug Mode

Enable debug logging:

```bash
# Update .env
DEBUG=true
LOG_LEVEL=DEBUG

# Restart services
docker-compose restart blockchain-api
```

### Performance Issues

```bash
# Profile application
make profile

# Check slow queries
make db-slow-queries

# Analyze database
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "ANALYZE;"

# Check indexes
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "\di"
```

## Backup and Recovery

### Backup Strategy

1. **Daily backups**: Automated daily backups at 2 AM
2. **Weekly full backups**: Complete database dumps
3. **Monthly archives**: Long-term storage
4. **Off-site replication**: Backup to remote storage

### Backup Procedures

```bash
# Create backup
bash scripts/backup-restore.sh backup

# Create full backup with compression
bash scripts/backup-restore.sh backup-full

# Backup specific tables
bash scripts/backup-restore.sh backup-custom "policies claims fitness_data"

# List all backups
bash scripts/backup-restore.sh list

# Verify backup integrity
bash scripts/backup-restore.sh verify backups/db_backup_20240101_120000.sql.gz
```

### Recovery Procedures

```bash
# Restore from backup
bash scripts/backup-restore.sh restore backups/db_backup_20240101_120000.sql.gz

# Restore to specific point in time
# (requires WAL archiving to be enabled)
docker-compose exec postgres pg_restore -d healthchain_blockchain backups/db_backup.dump

# Verify recovery
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT COUNT(*) FROM policies;"
```

### Disaster Recovery

1. **Assess damage**: Determine what data is lost
2. **Stop services**: Prevent further data loss
3. **Restore from backup**: Use most recent valid backup
4. **Verify data**: Check data integrity
5. **Resume services**: Bring system back online
6. **Monitor**: Watch for issues

```bash
# Complete disaster recovery procedure
docker-compose down
bash scripts/backup-restore.sh restore backups/db_backup_latest.sql.gz
docker-compose up -d
bash scripts/health-check.sh
```

## Maintenance

### Regular Maintenance Tasks

#### Daily
- Monitor health checks
- Review error logs
- Check disk space

#### Weekly
- Create backups
- Review performance metrics
- Update dependencies

#### Monthly
- Full system backup
- Database optimization
- Security audit
- Certificate renewal check

### Scheduled Maintenance

```bash
# Add to crontab for automated backups
0 2 * * * cd /path/to/private-blockchain && bash scripts/backup-restore.sh backup

# Add to crontab for health checks
*/30 * * * * cd /path/to/private-blockchain && bash scripts/health-check.sh

# Add to crontab for log cleanup
0 3 * * 0 cd /path/to/private-blockchain && docker-compose exec -T postgres psql -U healthchain -d healthchain_blockchain -c "SELECT audit.cleanup_old_logs();"
```

## Support and Documentation

- **API Documentation**: http://localhost:8000/docs
- **Configuration Guide**: See `CONFIGURATION_GUIDE.md`
- **Troubleshooting Guide**: See `TROUBLESHOOTING_GUIDE.md`
- **Architecture Documentation**: See `ARCHITECTURE.md`

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
