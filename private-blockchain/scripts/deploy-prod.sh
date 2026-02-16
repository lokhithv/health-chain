#!/bin/bash

# HealthChain Private Blockchain - Production Deployment Script
# This script deploys the blockchain to production environment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENV_FILE="$PROJECT_ROOT/.env.production"
BACKUP_DIR="$PROJECT_ROOT/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}HealthChain Private Blockchain${NC}"
echo -e "${GREEN}Production Deployment${NC}"
echo -e "${GREEN}========================================${NC}"

# Check if production environment file exists
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${RED}✗ Production environment file not found: $ENV_FILE${NC}"
    echo -e "${YELLOW}Please create .env.production with production settings${NC}"
    exit 1
fi

# Load production environment variables
export $(cat "$ENV_FILE" | grep -v '^#' | xargs)

# Verify required environment variables
REQUIRED_VARS=("DB_USER" "DB_PASSWORD" "DB_NAME" "VALIDATOR_PRIVATE_KEY" "API_HOST")
for var in "${REQUIRED_VARS[@]}"; do
    if [ -z "${!var}" ]; then
        echo -e "${RED}✗ Required environment variable not set: $var${NC}"
        exit 1
    fi
done

# Create backup directory
mkdir -p "$BACKUP_DIR"

echo -e "${YELLOW}Creating database backup...${NC}"
docker-compose exec -T postgres pg_dump -U "$DB_USER" "$DB_NAME" > "$BACKUP_DIR/db_backup_$TIMESTAMP.sql"
echo -e "${GREEN}✓ Database backup created: $BACKUP_DIR/db_backup_$TIMESTAMP.sql${NC}"

echo -e "${YELLOW}Pulling latest images...${NC}"
docker-compose pull

echo -e "${YELLOW}Building Docker images...${NC}"
docker-compose build --no-cache

echo -e "${YELLOW}Stopping old containers...${NC}"
docker-compose down

echo -e "${YELLOW}Starting services with production profile...${NC}"
docker-compose --profile production up -d

echo -e "${YELLOW}Waiting for services to be ready...${NC}"
sleep 15

# Health checks
echo -e "${YELLOW}Performing health checks...${NC}"

if docker-compose ps | grep -q "blockchain-api.*Up"; then
    echo -e "${GREEN}✓ Blockchain API is running${NC}"
else
    echo -e "${RED}✗ Blockchain API failed to start${NC}"
    docker-compose logs blockchain-api
    exit 1
fi

if docker-compose ps | grep -q "postgres.*Up"; then
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${RED}✗ PostgreSQL failed to start${NC}"
    docker-compose logs postgres
    exit 1
fi

if docker-compose ps | grep -q "redis.*Up"; then
    echo -e "${GREEN}✓ Redis is running${NC}"
else
    echo -e "${RED}✗ Redis failed to start${NC}"
    docker-compose logs redis
    exit 1
fi

if docker-compose ps | grep -q "nginx.*Up"; then
    echo -e "${GREEN}✓ Nginx is running${NC}"
else
    echo -e "${RED}✗ Nginx failed to start${NC}"
    docker-compose logs nginx
    exit 1
fi

echo -e "${YELLOW}Running database migrations...${NC}"
docker-compose exec -T blockchain-api python -m alembic upgrade head

echo -e "${YELLOW}Verifying API connectivity...${NC}"
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ API is responding to health checks${NC}"
else
    echo -e "${RED}✗ API health check failed${NC}"
    exit 1
fi

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Production Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${GREEN}Services:${NC}"
echo -e "  API: https://${API_HOST}"
echo -e "  API Docs: https://${API_HOST}/docs"
echo -e "  Database: Configured in .env.production"
echo ""
echo -e "${GREEN}Useful commands:${NC}"
echo -e "  View logs: docker-compose logs -f blockchain-api"
echo -e "  Stop services: docker-compose --profile production down"
echo -e "  Database backup: $BACKUP_DIR/db_backup_$TIMESTAMP.sql"
echo ""
