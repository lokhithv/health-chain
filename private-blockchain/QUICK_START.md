# HealthChain Private Blockchain - Quick Start Guide

## 5-Minute Setup

### Prerequisites
- Docker and Docker Compose installed
- Git installed
- 4GB RAM minimum

### Development Setup

```bash
# 1. Clone and navigate
git clone <repository-url>
cd private-blockchain

# 2. Create environment file
cp .env.example .env

# 3. Start services
docker-compose up -d

# 4. Run migrations
docker-compose exec blockchain-api python -m alembic upgrade head

# 5. Verify
curl http://localhost:8000/health
```

**Services are now running:**
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Database: localhost:5432

### Production Setup

```bash
# 1. Prepare environment
cp .env.production .env.production
# Edit .env.production with your settings

# 2. Generate SSL certificates
sudo certbot certonly --standalone -d healthchain.example.com
sudo cp /etc/letsencrypt/live/healthchain.example.com/fullchain.pem certs/cert.pem
sudo cp /etc/letsencrypt/live/healthchain.example.com/privkey.pem certs/key.pem

# 3. Deploy
bash scripts/deploy-prod.sh

# 4. Verify
bash scripts/health-check.sh
```

## Common Commands

### Using Make

```bash
# Development
make setup-dev          # Complete setup
make up                 # Start services
make down               # Stop services
make logs               # View logs
make test               # Run tests

# Deployment
make deploy-dev         # Deploy to development
make deploy-prod        # Deploy to production

# Database
make backup             # Create backup
make restore FILE=...   # Restore backup
make migrate            # Run migrations

# Monitoring
make health-check       # Health checks
make logs-api           # API logs
make db-stats           # Database stats
```

### Using Docker Compose

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Run tests
docker-compose exec blockchain-api pytest tests/

# Database shell
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain

# API shell
docker-compose exec blockchain-api python
```

### Using Scripts

```bash
# Deployment
bash scripts/deploy-dev.sh
bash scripts/deploy-prod.sh

# Database
bash scripts/migrate-db.sh upgrade head
bash scripts/backup-restore.sh backup
bash scripts/backup-restore.sh restore <file>

# Monitoring
bash scripts/health-check.sh
```

## API Endpoints

### Health & Status
- `GET /health` - Health check
- `GET /docs` - API documentation
- `GET /openapi.json` - OpenAPI schema

### Blockchain
- `GET /blocks` - List all blocks
- `GET /blocks/{index}` - Get specific block
- `GET /state` - Get current state

### Policies
- `POST /policies` - Create policy
- `GET /policies` - List policies
- `GET /policies/{id}` - Get policy
- `PUT /policies/{id}/activate` - Activate policy
- `PUT /policies/{id}/deactivate` - Deactivate policy

### Claims
- `POST /claims` - Submit claim
- `GET /claims` - List claims
- `GET /claims/{id}` - Get claim
- `PUT /claims/{id}/approve` - Approve claim
- `PUT /claims/{id}/reject` - Reject claim
- `PUT /claims/{id}/pay` - Pay claim

### Fitness
- `POST /fitness` - Submit fitness data
- `GET /fitness/{user_id}` - Get fitness data
- `GET /fitness/{user_id}/discount` - Get discount

### Transactions
- `POST /transactions` - Submit transaction
- `GET /transactions` - List transactions
- `GET /transactions/{id}` - Get transaction

## Configuration

### Environment Variables

**Development (.env)**
```bash
ENVIRONMENT=development
DEBUG=true
DATABASE_URL=sqlite:///./blockchain.db
API_HOST=0.0.0.0
API_PORT=8000
```

**Production (.env.production)**
```bash
ENVIRONMENT=production
DEBUG=false
DATABASE_URL=postgresql://user:password@host:5432/dbname
API_HOST=0.0.0.0
API_PORT=8000
VALIDATOR_PRIVATE_KEY=<your-private-key>
```

## Troubleshooting

### API not responding
```bash
# Check if container is running
docker-compose ps

# View logs
docker-compose logs blockchain-api

# Restart
docker-compose restart blockchain-api
```

### Database connection error
```bash
# Check database
docker-compose ps postgres

# View database logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Port already in use
```bash
# Change port in .env
API_PORT=8001

# Restart services
docker-compose restart
```

### Out of disk space
```bash
# Clean up Docker
docker system prune -a

# Remove old backups
bash scripts/backup-restore.sh cleanup 30
```

## Backup & Recovery

```bash
# Create backup
bash scripts/backup-restore.sh backup

# List backups
bash scripts/backup-restore.sh list

# Restore backup
bash scripts/backup-restore.sh restore backups/db_backup_20240101_120000.sql.gz

# Verify backup
bash scripts/backup-restore.sh verify backups/db_backup_20240101_120000.sql.gz
```

## Monitoring

```bash
# Health checks
bash scripts/health-check.sh

# View logs
docker-compose logs -f

# Database stats
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT * FROM blockchain.get_db_stats();"

# Connection stats
docker-compose exec postgres psql -U healthchain -d healthchain_blockchain -c "SELECT * FROM blockchain.get_connection_stats();"
```

## Testing

```bash
# Run all tests
docker-compose exec blockchain-api pytest tests/

# Run specific test file
docker-compose exec blockchain-api pytest tests/test_api.py

# Run with coverage
docker-compose exec blockchain-api pytest tests/ --cov=app --cov=core --cov=services

# Run specific test
docker-compose exec blockchain-api pytest tests/test_api.py::test_health_check
```

## Documentation

- **Deployment Guide**: See `DEPLOYMENT_GUIDE.md`
- **Configuration Guide**: See `CONFIGURATION_GUIDE.md` (to be created)
- **Troubleshooting**: See `TROUBLESHOOTING_GUIDE.md` (to be created)
- **Architecture**: See `ARCHITECTURE.md` (to be created)
- **API Docs**: http://localhost:8000/docs

## Support

For detailed information, see the full documentation in:
- `DEPLOYMENT_GUIDE.md` - Complete deployment procedures
- `PHASE_10_IMPLEMENTATION.md` - Implementation details
- `.kiro/specs/healthchain-private-blockchain/design.md` - System design
- `.kiro/specs/healthchain-private-blockchain/requirements.md` - Requirements

## Next Steps

1. **Development**: Start with `make setup-dev`
2. **Testing**: Run `make test` to verify setup
3. **Deployment**: Follow `DEPLOYMENT_GUIDE.md` for production
4. **Monitoring**: Use `make health-check` regularly
5. **Backup**: Set up automated backups with cron

## Quick Links

- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- GitHub: <repository-url>
- Issues: <issues-url>
